import uuid
from datetime import date

from fastapi import APIRouter, Query

from backend.dependencies import CurrentUserId, DbSession
from backend.schemas.habit import (
    HabitCreate,
    HabitLogRead,
    HabitRead,
    HabitToggleResult,
    HabitUpdate,
    HabitWithHistory,
)
from backend.services import habits as habits_service

router = APIRouter(prefix="/habits", tags=["habits"])


# ==================== LIST ====================
@router.get(
    "",
    response_model=list[HabitRead],
    summary="Список привычек",
    description=(
        "Возвращает привычки пользователя. "
        "Если передан `?date=YYYY-MM-DD`, в каждой привычке будет поле "
        "`done_on_date` — выполнена ли она в этот день. "
        "По умолчанию архивные привычки не показываются "
        "(`?include_archived=true` — показать все)."
    ),
)
async def list_habits(
    db: DbSession,
    user_id: CurrentUserId,
    on_date: date | None = Query(
        default=None,
        alias="date",
        description="Дата, на которую нужно проверить выполнение. Формат: YYYY-MM-DD",
        examples=["2025-08-23"],
    ),
    include_archived: bool = Query(
        default=False,
        description="Показывать ли архивные привычки",
    ),
) -> list[HabitRead]:
    rows = await habits_service.list_habits(
        db, uuid.UUID(user_id), on_date=on_date, include_archived=include_archived
    )
    return [
        HabitRead(
            id=h.id,
            title=h.title,
            emoji=h.emoji,
            color=h.color,
            archived=h.archived,
            created_at=h.created_at,
            done_on_date=done,
        )
        for h, done in rows
    ]


# ==================== CREATE ====================
@router.post(
    "",
    response_model=HabitRead,
    status_code=201,
    summary="Создать привычку",
)
async def create_habit(
    payload: HabitCreate,
    db: DbSession,
    user_id: CurrentUserId,
) -> HabitRead:
    habit = await habits_service.create_habit(
        db,
        uuid.UUID(user_id),
        title=payload.title,
        emoji=payload.emoji,
        color=payload.color,
    )
    return HabitRead.model_validate(habit)


# ==================== UPDATE ====================
@router.patch(
    "/{habit_id}",
    response_model=HabitRead,
    summary="Изменить привычку",
    description=(
        "Частичное обновление: можно передать только те поля, которые нужно изменить. "
        "`archived=true` — убрать из активных, `archived=false` — вернуть."
    ),
)
async def update_habit(
    habit_id: uuid.UUID,
    payload: HabitUpdate,
    db: DbSession,
    user_id: CurrentUserId,
) -> HabitRead:
    habit = await habits_service.update_habit(
        db,
        uuid.UUID(user_id),
        habit_id,
        payload.model_dump(exclude_unset=True),
    )
    return HabitRead.model_validate(habit)


# ==================== DELETE ====================
@router.delete(
    "/{habit_id}",
    status_code=204,
    summary="Удалить привычку навсегда",
    description=(
        "Удаляет привычку и все её отметки (каскадно). "
        "Если нужно просто убрать из активных — используйте "
        "`PATCH /habits/{id}` с `{\"archived\": true}`."
    ),
)
async def delete_habit(
    habit_id: uuid.UUID,
    db: DbSession,
    user_id: CurrentUserId,
) -> None:
    await habits_service.delete_habit(db, uuid.UUID(user_id), habit_id)


# ==================== TOGGLE ====================
@router.post(
    "/{habit_id}/toggle",
    response_model=HabitToggleResult,
    summary="Поставить или снять отметку выполнения",
    description=(
        "Переключает отметку «выполнено» у привычки на указанную дату.\n\n"
        "- Если отметки на эту дату нет — создаёт её, ответ `done: true`.\n"
        "- Если отметка есть — удаляет её, ответ `done: false`.\n\n"
        "Параметр `date` обязателен: отметка относится к конкретному дню, "
        "а не к «сегодня». Формат: `YYYY-MM-DD`."
    ),
)
async def toggle_habit(
    habit_id: uuid.UUID,
    db: DbSession,
    user_id: CurrentUserId,
    on_date: date = Query(
        alias="date",
        description="Дата, на которую ставится/снимается отметка. Формат: YYYY-MM-DD",
        examples=["2025-08-23"],
    ),
) -> HabitToggleResult:
    habit, done, created = await habits_service.toggle_habit(
        db, uuid.UUID(user_id), habit_id, on_date
    )
    return HabitToggleResult(
        habit_id=habit.id, date=on_date, done=done, created=created
    )


# ==================== HISTORY ====================
@router.get(
    "/history",
    response_model=list[HabitWithHistory],
    summary="История привычек за период",
    description=(
        "Возвращает все привычки пользователя и их отметки выполнения "
        "за указанный период. Даты — в формате `YYYY-MM-DD`. "
        "Например: `?date_from=2025-08-01&date_to=2025-08-31`.\n\n"
        "Если параметры не переданы, по умолчанию берутся последние 30 дней "
        "(с `date_to = сегодня` по `date_from = сегодня − 30 дней`).\n\n"
        "В ответе у каждой привычки есть массив `history` — только те дни, "
        "когда была отметка. Дни без отметок не включаются, чтобы ответ не разрастался.\n\n"
        "**Пример элемента `history`:**\n"
        "```json\n"
        '{"date": "2025-08-01", "done": true}\n'
        "```"
    ),
)
async def habits_history(
    db: DbSession,
    user_id: CurrentUserId,
    from_date: date | None = Query(
        default=None,
        alias="date_from",
        description="Начало периода, включительно. По умолчанию — 30 дней назад.",
        examples=["2025-08-01"],
    ),
    to_date: date | None = Query(
        default=None,
        alias="date_to",
        description="Конец периода, включительно. По умолчанию — сегодня.",
        examples=["2025-08-31"],
    ),
) -> list[HabitWithHistory]:
    rows = await habits_service.get_history(
        db, uuid.UUID(user_id), from_date=from_date, to_date=to_date
    )
    return [
        HabitWithHistory(
            id=h.id,
            title=h.title,
            emoji=h.emoji,
            color=h.color,
            archived=h.archived,
            created_at=h.created_at,
            done_on_date=False,
            history=[
                HabitLogRead(date=log.date, done=log.done) for log in logs
            ],
        )
        for h, logs in rows
    ]