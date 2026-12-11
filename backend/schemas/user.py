from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class AdaptationWeights(BaseModel):
    interest_match: float = Field(ge=0, le=1)
    source_bonus: float = Field(ge=0, le=1)
    recency: float = Field(ge=0, le=1)
    penalty_dislike: float = Field(ge=0, le=1)


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    birth_date: date
    interests: list[str]
    age: int
    zodiac: str
    adaptation_weights: AdaptationWeights
    created_at: datetime
    updated_at: datetime


class UserUpdate(BaseModel):
    birth_date: date | None = None
    interests: list[str] | None = Field(default=None, max_length=20)

    @field_validator("birth_date")
    @classmethod
    def validate_birth_date(cls, v: date | None) -> date | None:
        if v is None:
            return v
        if v > date.today():
            raise ValueError("Дата рождения не может быть в будущем")
        if v.year < 1900:
            raise ValueError("Дата рождения слишком далеко в прошлом")
        return v

    @field_validator("interests")
    @classmethod
    def normalize_interests(cls, v: list[str] | None) -> list[str] | None:
        if v is None:
            return v
        cleaned = [i.strip().lower() for i in v if i and i.strip()]
        # дедуп с сохранением порядка
        seen: set[str] = set()
        result: list[str] = []
        for i in cleaned:
            if i not in seen:
                seen.add(i)
                result.append(i)
        return result


class AdaptationState(BaseModel):
    weights: dict[str, float]
    defaults: dict[str, float]
    feedback_count: int
    last_feedback_at: datetime | None = None
    history: list[dict] = Field(default_factory=list)


class AdaptationResetResult(BaseModel):
    weights: dict[str, float]
    message: str = "Веса адаптации сброшены к начальным значениям"