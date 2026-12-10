import uuid
from datetime import date, timedelta

from fastapi import HTTPException
from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.habit import Habit, HabitLog

DEFAULT_HISTORY_DAYS = 30


# ==================== LIST ====================
async def list_habits(
    db: AsyncSession,
    user_id: uuid.UUID,
    on_date: date | None = None,
    include_archived: bool = False,
) -> list[tuple[Habit, bool]]:
    """
    Возвращает список (привычка, done_on_date). Если on_date is None —
    done_on_date всегда False.
    """
    stmt = select(Habit).where(Habit.user_id == user_id)
    if not include_archived:
        stmt = stmt.where(Habit.archived.is_(False))
    stmt = stmt.order_by(Habit.created_at.asc())

    habits = (await db.scalars(stmt)).all()
    if not habits:
        return []

    done_map: dict[uuid.UUID, bool] = {}
    if on_date is not None:
        habit_ids = [h.id for h in habits]
        log_stmt = select(HabitLog).where(
            and_(
                HabitLog.habit_id.in_(habit_ids),
                HabitLog.date == on_date,
            )
        )
        logs = (await db.scalars(log_stmt)).all()
        done_map = {log.habit_id: log.done for log in logs}

    return [(h, done_map.get(h.id, False)) for h in habits]


# ==================== CREATE ====================
async def create_habit(
    db: AsyncSession,
    user_id: uuid.UUID,
    title: str,
    emoji: str | None = None,
    color: str | None = None,
) -> Habit:
    habit = Habit(user_id=user_id, title=title, emoji=emoji, color=color)
    db.add(habit)
    await db.flush()
    await db.refresh(habit)
    return habit


# ==================== UPDATE ====================
async def update_habit(
    db: AsyncSession,
    user_id: uuid.UUID,
    habit_id: uuid.UUID,
    changes: dict,
) -> Habit:
    habit = await _get_owned_habit(db, habit_id, user_id)
    for field, value in changes.items():
        setattr(habit, field, value)
    await db.flush()
    await db.refresh(habit)
    return habit


# ==================== DELETE ====================
async def delete_habit(
    db: AsyncSession,
    user_id: uuid.UUID,
    habit_id: uuid.UUID,
) -> None:
    habit = await _get_owned_habit(db, habit_id, user_id)
    await db.delete(habit)
    await db.flush()


# ==================== TOGGLE ====================
async def toggle_habit(
    db: AsyncSession,
    user_id: uuid.UUID,
    habit_id: uuid.UUID,
    on_date: date,
) -> tuple[Habit, bool, bool]:
    """
    Возвращает (привычка, done_после, created_отметки).
    Семантика:
      - нет лога        -> создаём done=True, (True, True)
      - лог done=True   -> удаляем,         (False, False)
      - лог done=False  -> ставим done=True,(True, True)
    """
    habit = await _get_owned_habit(db, habit_id, user_id)

    log_stmt = select(HabitLog).where(
        and_(HabitLog.habit_id == habit.id, HabitLog.date == on_date)
    )
    log = (await db.scalars(log_stmt)).first()

    if log is None:
        log = HabitLog(habit_id=habit.id, date=on_date, done=True)
        db.add(log)
        await db.flush()
        return habit, True, True

    if log.done:
        await db.delete(log)
        await db.flush()
        return habit, False, False

    log.done = True
    await db.flush()
    return habit, True, True


# ==================== HISTORY ====================
async def get_history(
    db: AsyncSession,
    user_id: uuid.UUID,
    from_date: date | None = None,
    to_date: date | None = None,
) -> list[tuple[Habit, list[HabitLog]]]:
    """
    Возвращает список (привычка, [логи за период]).
    Если from/to не переданы — последние DEFAULT_HISTORY_DAYS дней.
    """
    today = date.today()
    to_date = to_date or today
    from_date = from_date or (to_date - timedelta(days=DEFAULT_HISTORY_DAYS))

    if from_date > to_date:
        raise HTTPException(
            status_code=400,
            detail="Параметр 'date_from' не может быть позже 'date_to'",
        )

    habits_stmt = (
        select(Habit)
        .where(Habit.user_id == user_id)
        .order_by(Habit.created_at.asc())
    )
    habits = (await db.scalars(habits_stmt)).all()
    if not habits:
        return []

    habit_ids = [h.id for h in habits]
    logs_stmt = select(HabitLog).where(
        and_(
            HabitLog.habit_id.in_(habit_ids),
            HabitLog.date >= from_date,
            HabitLog.date <= to_date,
        )
    )
    logs = (await db.scalars(logs_stmt)).all()

    logs_by_habit: dict[uuid.UUID, list[HabitLog]] = {}
    for log in logs:
        logs_by_habit.setdefault(log.habit_id, []).append(log)

    result: list[tuple[Habit, list[HabitLog]]] = []
    for h in habits:
        habit_logs = sorted(logs_by_habit.get(h.id, []), key=lambda x: x.date)
        result.append((h, habit_logs))
    return result


# ==================== HELPERS ====================
async def _get_owned_habit(
    db: AsyncSession, habit_id: uuid.UUID, user_id: uuid.UUID
) -> Habit:
    habit = await db.get(Habit, habit_id)
    if habit is None or habit.user_id != user_id:
        raise HTTPException(status_code=404, detail="Привычка не найдена")
    return habit