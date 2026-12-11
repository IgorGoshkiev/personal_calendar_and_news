from datetime import date

from pydantic import BaseModel, Field


class TarotCard(BaseModel):
    id: str
    name: str
    meaning_upright: str
    meaning_reversed: str


class TarotDrawRead(BaseModel):
    date: date
    card: TarotCard
    orientation: str = Field(pattern="^(upright|reversed)$")
    meaning: str
    reused: bool = Field(
        description="true — карта уже была вытянута на эту дату и возвращена повторно"
    )
    disclaimer: str = "Развлекательный контент. Не является предсказанием."


class DiceRollRead(BaseModel):
    value: int = Field(ge=1)
    sides: int = Field(ge=2)
    disclaimer: str = "Развлекательный контент."