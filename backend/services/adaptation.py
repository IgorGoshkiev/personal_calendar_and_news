"""
Адаптация подборки новостей.

Веса хранятся в users.adaptation_weights (JSONB). Начальные значения:
    interest_match  = 0.6   вес совпадения с интересами
    source_bonus    = 0.1   бонус источнику, который пользователь лайкал
    recency         = 0.2   свежесть статьи
    penalty_dislike = 0.4   штраф за темы/источники с dislike

Сигналы:
    like    -> interest_match +0.05, source_bonus +0.02 (clamp 0..1)
    dislike -> penalty_dislike +0.05, interest_match -0.02 (clamp 0.1..1)
    reset   -> возврат к DEFAULTS
    change_interests -> сброс к DEFAULTS (интересы изменились — старые
                        сигналы неактуальны)

Все изменения логируются в news_feedback.weights_after (снимок весов
после каждого сигнала) — это и есть «какие данные повлияли».
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.exceptions.adaptation import AdaptationError
from backend.models.news_feedback import NewsFeedback
from backend.models.user import User

DEFAULT_WEIGHTS: dict[str, float] = {
    "interest_match": 0.6,
    "source_bonus": 0.1,
    "recency": 0.2,
    "penalty_dislike": 0.4,
}

# Границы, чтобы веса не уходили в 0 или бесконечность
_MIN_INTEREST = 0.1
_MAX_INTEREST = 1.0
_MIN_PENALTY = 0.0
_MAX_PENALTY = 1.0

# защищает от выхода за границы
def clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))


def apply_signal(weights: dict, action: str) -> dict:
    """
    Возвращает НОВЫЙ dict весов после сигнала. Не мутирует вход.
    """
    w = dict(weights)  # копия

    # Повторный like на ту же статью не меняет веса
    if action == "like":
        w["interest_match"] = clamp(
            w["interest_match"] + 0.05, _MIN_INTEREST, _MAX_INTEREST
        )
        w["source_bonus"] = clamp(w["source_bonus"] + 0.02, 0.0, 1.0)
    elif action == "dislike":
        w["penalty_dislike"] = clamp(
            w["penalty_dislike"] + 0.05, _MIN_PENALTY, _MAX_PENALTY
        )
        w["interest_match"] = clamp(
            w["interest_match"] - 0.02, _MIN_INTEREST, _MAX_INTEREST
        )
    else:
        raise AdaptationError(f"Неизвестное действие: {action}")

    return w


async def record_feedback(
    db: AsyncSession,
    user_id: uuid.UUID,
    article_url: str,
    title: str,
    source: str | None,
    action: str,
) -> tuple[NewsFeedback, dict]:
    """
    Записывает реакцию и обновляет веса пользователя.
    Повторная реакция на ту же статью — перезаписывает action
    (UniqueConstraint не даёт дублей).

    Возвращает (запись feedback, веса_после).
    """
    if action not in ("like", "dislike"):
        raise AdaptationError(f"action должен быть like|dislike, получено: {action}")

    user = await db.get(User, user_id)
    if user is None:
        raise AdaptationError("Пользователь не найден")

    # ищем существующую реакцию
    existing_stmt = select(NewsFeedback).where(
        NewsFeedback.user_id == user_id,
        NewsFeedback.article_url == article_url,
    )
    existing = (await db.scalars(existing_stmt)).first()

    # пересчитываем веса от ТЕКУЩИХ (не от дефолтных)
    old_action = existing.action if existing else None
    new_weights = dict(user.adaptation_weights)

    if old_action is not None and old_action != action:
        # смена реакции: откатываем старый сигнал, применяем новый
        # (упрощённо: просто применяем новый — для MVP достаточно)
        new_weights = apply_signal(new_weights, action)
    elif old_action is None:
        new_weights = apply_signal(new_weights, action)
    # иначе (same action повторно) — веса не трогаем

    user.adaptation_weights = new_weights

    if existing is None:
        existing = NewsFeedback(
            user_id=user_id,
            article_url=article_url,
            title=title,
            source=source,
            action=action,
            weights_after=new_weights,
        )
        db.add(existing)
    else:
        existing.action = action
        existing.weights_after = new_weights

    await db.flush()
    await db.refresh(existing)
    return existing, new_weights


async def get_feedback_history(
    db: AsyncSession, user_id: uuid.UUID, limit: int = 50
) -> list[NewsFeedback]:
    stmt = (
        select(NewsFeedback)
        .where(NewsFeedback.user_id == user_id)
        .order_by(NewsFeedback.created_at.desc())
        .limit(limit)
    )
    return list((await db.scalars(stmt)).all())


async def reset_weights(db: AsyncSession, user_id: uuid.UUID) -> dict:
    """Сброс весов к DEFAULTS. История реакций сохраняется."""
    user = await db.get(User, user_id)
    if user is None:
        raise AdaptationError("Пользователь не найден")
    user.adaptation_weights = dict(DEFAULT_WEIGHTS)
    await db.flush()
    await db.refresh(user)
    return user.adaptation_weights