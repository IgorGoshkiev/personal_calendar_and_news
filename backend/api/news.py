from fastapi import APIRouter, Query

from backend.dependencies import DbSession
from backend.schemas.news import NewsArticle, NewsResponse
from backend.services import news as news_service

router = APIRouter(prefix="/news", tags=["news"])


@router.get(
    "",
    response_model=NewsResponse,
    summary="Подборка новостей",
    description=(
        "Возвращает подборку новостей. Провайдер выбирается автоматически:\n"
        "1. GNews (если задан `GNEWS_API_KEY`),\n"
        "2. RSS-ленты (TechCrunch, BBC) — резерв без ключа,\n"
        "3. Sample-данные — если внешние источники недоступны.\n\n"
        "Имя провайдера возвращается в поле `provider`, "
        "признак кэша — в `from_cache`. Кэш — 15 минут.\n\n"
        "Пока без персонализации: возвращаются новости по общему запросу. "
        "Адаптация под интересы и реакции — следующий подшаг."
    ),
)
async def get_news(
    q: str = Query(default="", description="Поисковый запрос (для GNews)"),
    limit: int = Query(default=20, ge=1, le=50),
) -> NewsResponse:
    articles, provider, from_cache = await news_service.get_news(
        query=q, limit=limit
    )
    normalized = [news_service.normalize_article(a) for a in articles]
    return NewsResponse(
        articles=[NewsArticle(**a) for a in normalized],
        provider=provider,
        from_cache=from_cache,
        total=len(normalized),
        query=q,
    )