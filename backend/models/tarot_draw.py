import uuid
from datetime import date

from sqlalchemy import Date, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from backend.models.base import Base, TimestampMixin, UUIDMixin


class TarotDraw(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "tarot_draws"
    __table_args__ = (
        # одна карта на пользователя+дату (правило повторного получения)
        UniqueConstraint("user_id", "date", name="uq_tarot_user_date"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    card_id: Mapped[str] = mapped_column(String(64), nullable=False)
    # "upright" | "reversed"
    orientation: Mapped[str] = mapped_column(String(16), nullable=False)