import uuid
from datetime import date

from fastapi import APIRouter

from backend.dependencies import CurrentUserId, DbSession
from backend.schemas.calendar import CalendarDay
from backend.services import calendar as calendar_service

router = APIRouter(prefix="/calendar", tags=["calendar"])


@router.get(
    "/{target_date}",
    response_model=CalendarDay,
    summary="Календарь на дату",
    description=(
        "Возвращает «установку дня», «гороскоп», аркан дня и знак зодиака "
        "для выбранной даты. Знак зодиака пользователя (`zodiac`) берётся "
        "из даты рождения, знак дня (`zodiac_of_day`) — из запрошенной даты. "
        "Все тексты генерируются детерминированно: один и тот же день "
        "и знак дают один и тот же текст. Контент развлекательный."
    ),
)
async def get_calendar_day(
    target_date: date,
    db: DbSession,
    user_id: CurrentUserId,
) -> CalendarDay:
    data = await calendar_service.get_calendar_day(
        db, uuid.UUID(user_id), target_date
    )
    return CalendarDay(**data)