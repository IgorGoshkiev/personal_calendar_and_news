from datetime import datetime

from pydantic import BaseModel, Field


class NewsArticle(BaseModel):
    title: str
    description: str
    url: str
    source: str
    published_at: datetime | None = None


class NewsResponse(BaseModel):
    articles: list[NewsArticle]
    provider: str = Field(description="gnews | rss | sample")
    from_cache: bool
    total: int
    query: str = ""