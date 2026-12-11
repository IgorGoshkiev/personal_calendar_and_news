import time
import re

from datetime import datetime, timezone
from backend.config import settings
from backend.models.user import User
from backend.services.news_providers import fetch_news

# Простой in-memory кэш: {(query, limit): (expires_at, articles, provider)}
_cache: dict[tuple[str, int], tuple[float, list[dict], str]] = {}


def _cache_key(query: str, limit: int) -> tuple[str, int]:
    return query.strip().lower(), limit


async def get_news(query: str = "", limit: int = 20) -> tuple[list[dict], str, bool]:
    """
    Возвращает (статьи, провайдер, from_cache).
    Кэш на settings.NEWS_CACHE_TTL_SECONDS (по умолчанию 15 минут).
    """
    key = _cache_key(query, limit)
    now = time.time()

    cached = _cache.get(key)
    if cached is not None:
        expires_at, articles, provider = cached
        if expires_at > now:
            return articles, provider, True

    articles, provider = await fetch_news(query=query, limit=limit)
    _cache[key] = (
        now + settings.NEWS_CACHE_TTL_SECONDS,
        articles,
        provider,
    )
    return articles, provider, False


def clear_cache() -> None:
    """Для тестов и ручного сброса."""
    _cache.clear()


def normalize_article(article: dict) -> dict:
    """Приводит статью к единому виду для ответа (без адаптации)."""
    return {
        "title": article.get("title", "").strip(),
        "description": (article.get("description") or "").strip(),
        "url": article.get("url", ""),
        "source": article.get("source", "unknown"),
        "published_at": article.get("published_at"),
    }


# ==================== РАНЖИРОВАНИЕ ====================
_WORD_RE = re.compile(r"\w+", re.UNICODE)


def _tokens(text: str) -> set[str]:
    return {w.lower() for w in _WORD_RE.findall(text or "") if len(w) > 2}


def _recency_score(published_at: str | None) -> float:
    """0..1: свежие статьи — ближе к 1. Нет даты — 0.3 (нейтрально)."""
    if not published_at:
        return 0.3
    try:
        dt = datetime.fromisoformat(published_at.replace("Z", "+00:00"))
    except ValueError:
        return 0.3
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    hours = (datetime.now(timezone.utc) - dt).total_seconds() / 3600
    if hours <= 1:
        return 1.0
    if hours <= 24:
        return 0.8
    if hours <= 24 * 7:
        return 0.5
    return 0.2


def score_article(
    article: dict,
    interests: list[str],
    weights: dict,
    source_likes: set[str],
) -> tuple[float, list[str]]:
    """
    Возвращает (score, reasons). reasons — человекочитаемые причины,
    почему статья в подборке и почему у неё такой порядок.
    """
    reasons: list[str] = []
    score = 0.0

    # 1) совпадение с интересами
    interest_set = {i.lower() for i in interests}
    text_tokens = _tokens(article.get("title", "") + " " + article.get("description", ""))
    matched = sorted(interest_set & text_tokens)
    if matched:
        add = weights["interest_match"] * min(len(matched), 3) / 3
        score += add
        reasons.append(f"совпадает с интересами: {', '.join(matched)}")
    elif interest_set:
        # небольшой штраф за полное несовпадение
        score -= 0.1 * weights["interest_match"]
        reasons.append("нет совпадений с интересами")

    # 2) бонус источнику, который пользователь лайкал
    src = (article.get("source") or "").lower()
    if src and src in source_likes:
        score += weights["source_bonus"]
        reasons.append(f"источник «{article['source']}» часто отмечался как интересный")

    # 3) свежесть
    rec = _recency_score(article.get("published_at"))
    score += weights["recency"] * rec
    if rec >= 0.8:
        reasons.append("свежая статья")

    # 4) штраф за источники/темы с dislike
    # (упрощённо: если источник в source_likes — бонус уже дан;
    #  dislike-штраф применяем, если в тексте есть токены из disliked-статей)
    # Для MVP: не усложняем, penalty_dislike влияет через interest_match.

    return round(score, 3), reasons


async def rank_news(
    articles: list[dict],
    user: User,
    db,  # AsyncSession — для чтения feedback (source_likes)
) -> list[dict]:
    """
    Сортирует статьи по score, добавляет score + reasons.
    """
    from sqlalchemy import select
    from backend.models.news_feedback import NewsFeedback

    # источники, которые пользователь лайкал
    likes_stmt = select(NewsFeedback.source).where(
        NewsFeedback.user_id == user.id,
        NewsFeedback.action == "like",
    )
    liked_sources = {s.lower() for s in (await db.scalars(likes_stmt)).all() if s}

    enriched: list[dict] = []
    for a in articles:
        norm = normalize_article(a)
        score, reasons = score_article(
            norm, user.interests, user.adaptation_weights, liked_sources
        )
        enriched.append({**norm, "score": score, "reasons": reasons})

    enriched.sort(key=lambda x: x["score"], reverse=True)
    return enriched