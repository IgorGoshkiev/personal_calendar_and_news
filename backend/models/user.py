from datetime import date

from sqlalchemy import Date
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from backend.models.base import Base, TimestampMixin, UUIDMixin


class User(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "users"

    birth_date: Mapped[date] = mapped_column(Date, nullable=False)
    # список интересов: ["tech", "science", "finance", ...]
    interests: Mapped[list[str]] = mapped_column(
        JSONB, nullable=False, default=list, server_default="[]"
    )
    # веса адаптации; сбрасываются в дефолт через API
    adaptation_weights: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        default=lambda: {
            "interest_match": 0.6,
            "source_bonus": 0.1,
            "recency": 0.2,
            "penalty_dislike": 0.4,
        },
        server_default=(
            '{"interest_match": 0.6, "source_bonus": 0.1, '
            '"recency": 0.2, "penalty_dislike": 0.4}'
        ),
    )