from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


# ==================== CREATE / UPDATE ====================
class HabitCreate(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    emoji: str | None = Field(default=None, max_length=8)
    color: str | None = Field(default=None, max_length=16)

    @field_validator("title")
    @classmethod
    def strip_title(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Название привычки не может быть пустым")
        return v


class HabitUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=120)
    emoji: str | None = Field(default=None, max_length=8)
    color: str | None = Field(default=None, max_length=16)
    archived: bool | None = None

    @field_validator("title")
    @classmethod
    def strip_title(cls, v: str | None) -> str | None:
        if v is None:
            return v
        v = v.strip()
        if not v:
            raise ValueError("Название привычки не может быть пустым")
        return v


# ==================== READ ====================
class HabitRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    emoji: str | None
    color: str | None
    archived: bool
    created_at: datetime
    # отметка на запрошенную дату (заполняется в роутере)
    done_on_date: bool = False


class HabitLogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    date: date
    done: bool


class HabitWithHistory(HabitRead):
    history: list[HabitLogRead] = Field(default_factory=list)


# ==================== TOGGLE ====================
class HabitToggleResult(BaseModel):
    habit_id: UUID
    date: date
    done: bool  # новое состояние отметки
    created: bool  # true, если отметка появилась, false — если снята