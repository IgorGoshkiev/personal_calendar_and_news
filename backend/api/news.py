import uuid

from fastapi import APIRouter, HTTPException, Query

from backend.dependencies import CurrentUserId, DbSession
from backend.models.user import User
from backend.schemas.news import (
    FeedbackCreate,
    FeedbackRead,
    NewsArticle,
    NewsResponse,
)
from backend.services import adaptation as adaptation_service
from backend.services import news as news_service

router = APIRouter(prefix="/news", tags=["news"])


@router.get(
    "",
    response_model=NewsResponse,
    summary="Подборка новостей с адаптацией",
    description=(
        "Провайдеры: GNews → RSS → sample (каскадный fallback). "
        "Статьи ранжируются по весам адаптации пользователя. "
        "У каждой статьи есть `score` и `reasons` — почему она в подборке "
        "и почему такой порядок. `adaptation_weights` показывает веса, "
        "с которыми считался score.\n\n"
        "Кэш 15 минут. После `POST /news/feedback` кэш инвалидируется."
    ),
)
async def get_news(
    db: DbSession,
    user_id: CurrentUserId,
    q: str = Query(default="", description="Поисковый запрос (для GNews)"),
    limit: int = Query(default=20, ge=1, le=50),
) -> NewsResponse:
    uid = uuid.UUID(user_id)
    user = await db.get(User, uid)
    if user is None:
        raise HTTPException(status_code=404, detail="Профиль не найден")

    # смена интересов не инвалидирует кэш по query,
    # поэтому в query добавляем интересы — так кэш промахнётся
    effective_query = q or " ".join(user.interests) or "news"

    articles, provider, from_cache = await news_service.get_news(
        query=effective_query, limit=limit
    )
    ranked = await news_service.rank_news(articles, user, db)

    return NewsResponse(
        articles=[NewsArticle(**a) for a in ranked],
        provider=provider,
        from_cache=from_cache,
        total=len(ranked),
        query=effective_query,
        adaptation_weights=user.adaptation_weights,
    )


@router.post(
    "/feedback",
    response_model=FeedbackRead,
    summary="Реакция на статью (like / dislike)",
    description=(
        "Сигнал адаптации. Меняет веса пользователя и сохраняет снимок "
        "`weights_after`. Повторная реакция на ту же статью перезаписывается "
        "(одна реакция на URL). Кэш новостей инвалидируется, "
        "следующий `GET /news` вернёт пересортированную подборку."
    ),
)
async def post_feedback(
    payload: FeedbackCreate,
    db: DbSession,
    user_id: CurrentUserId,
) -> FeedbackRead:
    feedback, weights = await adaptation_service.record_feedback(
        db,
        uuid.UUID(user_id),
        article_url=payload.url,
        title=payload.title,
        source=payload.source,
        action=payload.action,
    )
    news_service.clear_cache()

    return FeedbackRead(
        id=str(feedback.id),
        article_url=feedback.article_url,
        action=feedback.action,
        weights_after=weights,
        created_at=feedback.created_at,
    )