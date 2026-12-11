import uuid

from fastapi import APIRouter

from backend.dependencies import CurrentUserId, DbSession
from backend.schemas.user import (
    AdaptationResetResult,
    AdaptationState,
    AdaptationWeights,
    UserRead,
    UserUpdate,
)
from backend.services import adaptation as adaptation_service
from backend.services import profile as profile_service

router = APIRouter(prefix="/profile", tags=["profile"])


def _to_read(user, age: int, zodiac: str) -> UserRead:
    return UserRead(
        id=user.id,
        birth_date=user.birth_date,
        interests=user.interests,
        age=age,
        zodiac=zodiac,
        adaptation_weights=AdaptationWeights(**user.adaptation_weights),
        created_at=user.created_at,
        updated_at=user.updated_at,
    )


@router.get(
    "",
    response_model=UserRead,
    summary="Профиль пользователя",
    description=(
        "Возвращает профиль: дату рождения, интересы, рассчитанные возраст и знак зодиака, "
        "текущие веса адаптации новостей."
    ),
)
async def get_profile(db: DbSession, user_id: CurrentUserId) -> UserRead:
    user = await profile_service.get_user(db, uuid.UUID(user_id))
    age, zodiac = profile_service.compute_age_and_zodiac(user)
    return _to_read(user, age, zodiac)


@router.put(
    "",
    response_model=UserRead,
    summary="Обновить профиль",
    description=(
        "Частичное обновление: можно передать только `birth_date`, только `interests`, "
        "или оба поля. `birth_date` не может быть в будущем и раньше 1900 года. "
        "Интересы нормализуются: trim, lower, дедупликация."
    ),
)
async def update_profile(
    payload: UserUpdate,
    db: DbSession,
    user_id: CurrentUserId,
) -> UserRead:
    user = await profile_service.update_user(
        db,
        uuid.UUID(user_id),
        payload.model_dump(exclude_unset=True),
    )
    age, zodiac = profile_service.compute_age_and_zodiac(user)
    return _to_read(user, age, zodiac)


@router.get(
    "/adaptation",
    response_model=AdaptationState,
    summary="Состояние адаптации",
    description=(
            "Текущие веса, начальные значения, количество реакций и история "
            "последних 50 сигналов с весами после каждого."
    ),
)
async def get_adaptation(db: DbSession, user_id: CurrentUserId) -> AdaptationState:
    user = await profile_service.get_user(db, uuid.UUID(user_id))
    history = await adaptation_service.get_feedback_history(
        db, uuid.UUID(user_id), limit=50
    )
    return AdaptationState(
        weights=user.adaptation_weights,
        defaults=adaptation_service.DEFAULT_WEIGHTS,
        feedback_count=len(history),
        last_feedback_at=history[0].created_at if history else None,
        history=[
            {
                "id": str(f.id),
                "article_url": f.article_url,
                "title": f.title,
                "action": f.action,
                "weights_after": f.weights_after,
                "created_at": f.created_at.isoformat(),
            }
            for f in history
        ],
    )


@router.post(
    "/adaptation/reset",
    response_model=AdaptationResetResult,
    summary="Сбросить веса адаптации",
    description=(
            "Возвращает веса к начальным значениям. История реакций сохраняется "
            "(её видно в `GET /profile/adaptation`), но на ранжирование "
            "она больше не влияет."
    ),
)
async def reset_adaptation(
        db: DbSession, user_id: CurrentUserId
) -> AdaptationResetResult:
    weights = await adaptation_service.reset_weights(db, uuid.UUID(user_id))
    return AdaptationResetResult(weights=weights)
