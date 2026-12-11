import time

from backend.config import settings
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
