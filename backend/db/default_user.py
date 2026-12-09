import uuid
from datetime import date

from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.user import User

# фиксированный UUID «текущего пользователя» (MVP без auth)
DEFAULT_USER_ID = uuid.UUID("00000000-0000-0000-0000-000000000001")


async def ensure_default_user(session: AsyncSession) -> User:
    user = await session.get(User, DEFAULT_USER_ID)
    if user is not None:
        return user

    user = User(
        id=DEFAULT_USER_ID,
        birth_date=date(1990, 1, 1),  # дефолт, пользователь поменяет через PUT /profile
        interests=[],
    )
    session.add(user)
    await session.flush()
    return user