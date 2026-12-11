import uuid
from datetime import date

from fastapi import APIRouter, Query

from backend.dependencies import CurrentUserId, DbSession
from backend.schemas.entertainment import DiceRollRead, TarotDrawRead
from backend.services import dice as dice_service
from backend.services import tarot as tarot_service

router = APIRouter(prefix="/entertainment", tags=["entertainment"])


@router.post(
    "/tarot",
    response_model=TarotDrawRead,
    summary="Вытянуть карту Таро на дату",
    description=(
        "Вытягивает случайную карту из 22 старших арканов на указанную дату "
        "(по умолчанию — сегодня).\n\n"
        "**Правило повторного получения:** на одну дату — одна карта. "
        "Повторный вызов без `force` вернёт ту же карту с `reused: true`. "
        "Чтобы перевытянуть — передайте `?force=true`, старая карта будет заменена.\n\n"
        "Карта появляется только после действия пользователя (POST-запрос). "
        "Контент развлекательный."
    ),
)
async def draw_tarot(
    db: DbSession,
    user_id: CurrentUserId,
    target_date: date | None = Query(
        default=None,
        alias="date",
        description="Дата расклада. По умолчанию — сегодня.",
        examples=["2025-08-23"],
    ),
    force: bool = Query(
        default=False,
        description="Перевытянуть карту, если на эту дату уже есть расклад",
    ),
) -> TarotDrawRead:
    target = target_date or date.today()
    draw, reused = await tarot_service.get_or_draw_card(
        db, uuid.UUID(user_id), target, force=force
    )
    data = tarot_service.enrich_draw(draw)
    data["reused"] = reused
    return TarotDrawRead(**data)


@router.post(
    "/dice",
    response_model=DiceRollRead,
    summary="Бросить кубик",
    description=(
        "Бросает виртуальный кубик (по умолчанию 6 граней). "
        "Каждый вызов — новый бросок, история не сохраняется: "
        "повторный бросок — естественное действие пользователя."
    ),
)
async def roll_dice(
    sides: int = Query(
        default=6,
        ge=2,
        le=100,
        description="Количество граней кубика",
    ),
) -> DiceRollRead:
    result = dice_service.roll_dice(sides=sides)
    return DiceRollRead(**result)