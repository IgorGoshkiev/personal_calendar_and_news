import uuid

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.user import User
from backend.services.astrology import calculate_age, zodiac_sign


async def get_user(db: AsyncSession, user_id: uuid.UUID) -> User:
    """Возвращает пользователя или 404. Единая точка для всех сервисов."""
    user = await db.get(User, user_id)
    if user is None:
        # не должно случаться: seed создаёт пользователя при старте
        raise HTTPException(status_code=404, detail="Профиль не найден")
    return user


async def update_user(
    db: AsyncSession,
    user_id: uuid.UUID,
    changes: dict,
) -> User:
    """
    Частичное обновление профиля. `changes` — уже провалидированный
    model_dump(exclude_unset=True) из UserUpdate.
    """
    user = await get_user(db, user_id)

    if "birth_date" in changes and changes["birth_date"] is not None:
        user.birth_date = changes["birth_date"]

    if "interests" in changes and changes["interests"] is not None:
        user.interests = changes["interests"]


    await db.flush()
    await db.refresh(user)
    return user


def compute_age_and_zodiac(user: User) -> tuple[int, str]:
    """Вычисляемые поля профиля — в одном месте."""
    return calculate_age(user.birth_date), zodiac_sign(user.birth_date)