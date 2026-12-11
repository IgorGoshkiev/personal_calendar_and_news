"""
Провайдеры новостей. Каждый возвращает list[dict] с полями:
    title, description, url, source, published_at (ISO 8601 str | None)

Выбор провайдера:
    GNEWS_API_KEY задан + NEWS_PROVIDER in (auto, gnews)  -> GNews
    иначе/при ошибке                                      -> RSS
    при ошибке RSS                                        -> sample
"""

import json
from datetime import datetime, timezone
from pathlib import Path

import feedparser
import httpx

from backend.config import settings
from backend.exceptions.news_providers import NewsProviderError

SAMPLE_PATH = Path(__file__).parent.parent / "data" / "news_sample.json"

GNEWS_URL = "https://gnews.io/api/v4/top-headlines"

# RSS-ленты резервного провайдера (бесплатные, без ключа)
RSS_FEEDS = [
    "https://techcrunch.com/feed/",
    "http://feeds.bbci.co.uk/news/world/rss.xml",
]


# ==================== GNEWS ====================
async def fetch_gnews(query: str, limit: int = 20) -> list[dict]:
    if not settings.GNEWS_API_KEY:
        raise NewsProviderError("GNEWS_API_KEY не задан")

    params = {
        "q": query or "news",
        "lang": "en",
        "max": limit,
        "apikey": settings.GNEWS_API_KEY,
    }
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(GNEWS_URL, params=params)
            resp.raise_for_status()
            data = resp.json()
    except (httpx.HTTPError, ValueError) as e:
        raise NewsProviderError(f"GNews недоступен: {e}") from e

    articles = data.get("articles", [])
    return [
        {
            "title": a.get("title", ""),
            "description": a.get("description", ""),
            "url": a.get("url", ""),
            "source": (a.get("source") or {}).get("name", "GNews"),
            "published_at": a.get("publishedAt"),
        }
        for a in articles
        if a.get("url")
    ]


# ==================== RSS ====================
async def fetch_rss(limit: int = 20) -> list[dict]:
    results: list[dict] = []
    async with httpx.AsyncClient(timeout=10.0) as client:
        for feed_url in RSS_FEEDS:
            try:
                resp = await client.get(feed_url)
                resp.raise_for_status()
            except httpx.HTTPError:
                continue  # одна лента упала — не повод ронять всё

            parsed = feedparser.parse(resp.text)
            source_name = parsed.feed.get("title", feed_url)

            for entry in parsed.entries[:limit]:
                published = None
                if entry.get("published_parsed"):
                    published = datetime(
                        *entry.published_parsed[:6], tzinfo=timezone.utc
                    ).isoformat()

                results.append(
                    {
                        "title": entry.get("title", ""),
                        "description": entry.get("summary", ""),
                        "url": entry.get("link", ""),
                        "source": source_name,
                        "published_at": published,
                    }
                )
            if len(results) >= limit:
                break

    if not results:
        raise NewsProviderError("RSS-ленты недоступны или пусты")
    return results[:limit]


# ==================== SAMPLE ====================
def fetch_sample(limit: int = 20) -> list[dict]:
    if not SAMPLE_PATH.exists():
        raise NewsProviderError("sample-файл новостей не найден")
    with SAMPLE_PATH.open("r", encoding="utf-8") as f:
        data = json.load(f)
    return data[:limit]


# ==================== FACADE ====================
async def fetch_news(query: str = "", limit: int = 20) -> tuple[list[dict], str]:
    """
    Возвращает (список статей, имя провайдера).
    Порядок: gnews -> rss -> sample.
    Имя провайдера отдаём в ответ, чтобы фронт/проверяющий видел источник.
    """
    provider_choice = settings.NEWS_PROVIDER.lower()

    if provider_choice in ("auto", "gnews") and settings.GNEWS_API_KEY:
        try:
            return await fetch_gnews(query, limit), "gnews"
        except NewsProviderError:
            pass  # падаем на RSS

    if provider_choice in ("auto", "rss", "gnews"):
        try:
            return await fetch_rss(limit), "rss"
        except NewsProviderError:
            pass  # падаем на sample

    return fetch_sample(limit), "sample"
