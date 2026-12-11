from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.config import settings
from backend.database import AsyncSessionLocal
from backend.db.default_user import ensure_default_user

from backend.api import calendar, habits, entertainment, news, profile



@asynccontextmanager
async def lifespan(_app: FastAPI):
    # здесь позже: seed фиксированного пользователя
    async with AsyncSessionLocal() as session:
        await ensure_default_user(session)
        await session.commit()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    lifespan=lifespan,
)

app.include_router(profile.router)
app.include_router(calendar.router)
app.include_router(habits.router)
app.include_router(entertainment.router)
app.include_router(news.router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["system"])
async def health() -> dict[str, str]:
    return {"status": "ok", "version": settings.APP_VERSION}