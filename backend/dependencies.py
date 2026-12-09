from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database import get_db
from backend.db.default_user import  DEFAULT_USER_ID

DbSession = Annotated[AsyncSession, Depends(get_db)]


def get_current_user_id() -> str:
    """
    MVP без auth: всегда один и тот же пользователь.
    В будущем здесь будет разбор JWT/сессии.
    """
    return str(DEFAULT_USER_ID)


CurrentUserId = Annotated[str, Depends(get_current_user_id)]