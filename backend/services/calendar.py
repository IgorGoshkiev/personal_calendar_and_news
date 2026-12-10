from datetime import date

from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.user import User
from backend.services.astrology import (
    daily_horoscope,
    daily_setting,
    daily_tarot_hint,
    zodiac_sign,
)


def build_calendar_day(user: User | None, target_date: date) -> dict:
    """
    Собирает данные для плитки календаря на дату.
    Возвращает dict — без привязки к Pydantic, чтобы сервис
    можно было переиспользовать (CLI, тесты, будущий gRPC).
    """
    sign = zodiac_sign(user.birth_date) if user else "Козерог"
    return {
        "date": target_date,
        "zodiac": sign,
        "zodiac_of_day": zodiac_sign(target_date),
        "setting": daily_setting(target_date, sign),
        "horoscope": daily_horoscope(target_date, sign),
        "tarot_hint": daily_tarot_hint(target_date, sign),
    }


async def get_calendar_day(
    db: AsyncSession,
    user_id,
    target_date: date,
) -> dict:
    """
    Загружает пользователя и собирает календарный день.
    Вынесено из API, чтобы API не знал про User.
    """
    user = await db.get(User, user_id)
    return build_calendar_day(user, target_date)