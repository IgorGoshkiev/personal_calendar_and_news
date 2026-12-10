from datetime import date

from pydantic import BaseModel


class CalendarDay(BaseModel):
    date: date
    zodiac: str          # личный знак пользователя (из birth_date)
    zodiac_of_day: str   # знак дня (по запрошенной дате)
    setting: str
    horoscope: str
    tarot_hint: str
    disclaimer: str = "Развлекательный контент. Не является предсказанием."