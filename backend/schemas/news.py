from datetime import datetime

from pydantic import BaseModel, Field


class NewsArticle(BaseModel):
    title: str
    description: str
    url: str
    source: str
    published_at: datetime | None = None
    # --- адаптация ---
    score: float = Field(default=0.0, description="Чем выше — тем релевантнее")
    reasons: list[str] = Field(
        default_factory=list,
        description="Почему статья в подборке и почему такой порядок",
    )


class NewsResponse(BaseModel):
    articles: list[NewsArticle]
    provider: str
    from_cache: bool
    total: int
    query: str = ""
    adaptation_weights: dict[str, float] = Field(
        default_factory=dict,
        description="Веса, с которыми считался score (для прозрачности)",
    )


class FeedbackCreate(BaseModel):
    url: str = Field(min_length=1, max_length=2048)
    title: str = Field(min_length=1, max_length=512)
    source: str | None = Field(default=None, max_length=120)
    action: str = Field(pattern="^(like|dislike)$")


class FeedbackRead(BaseModel):
    id: str
    article_url: str
    action: str
    weights_after: dict[str, float]
    created_at: datetime