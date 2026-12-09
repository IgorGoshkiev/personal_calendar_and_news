from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from backend.config import settings

# ==================== ASYNC ENGINE ====================
async_engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_pre_ping=True,     # переживает перезапуск контейнера Postgres
    pool_size=5,            # dev: одного пользователя хватает с запасом
    max_overflow=10,
)

AsyncSessionLocal = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


# ==================== FASTAPI DEPENDENCY ====================
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Сессия на один запрос. Commit при успехе, rollback при исключении.
    Endpoint'ы не вызывают commit руками.
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise