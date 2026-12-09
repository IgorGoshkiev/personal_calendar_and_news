import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from backend.models.base import Base, UUIDMixin


class NewsFeedback(Base, UUIDMixin):
    __tablename__ = "news_feedback"
    __table_args__ = (
        # повторный лайк той же статьи не должен раздувать веса. Логика: если запись есть — перезаписываем action
        UniqueConstraint("user_id", "article_url", name="uq_feedback_user_url"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    article_url: Mapped[str] = mapped_column(String(2048), nullable=False)
    title: Mapped[str] = mapped_column(String(512), nullable=False)
    source: Mapped[str | None] = mapped_column(String(120), nullable=True)
    action: Mapped[str] = mapped_column(String(16), nullable=False)
    # требование «покажите, какие данные изменили поведение системы. Храним снимок весов после каждого сигнала — на фронте можно показать график/историю, а в README описать.
    weights_after: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )