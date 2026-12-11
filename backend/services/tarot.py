import random
import uuid
from datetime import date

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.tarot_draw import TarotDraw
from backend.services.tarot_deck import MAJOR_ARCANA, card_by_id


def _draw_random_card() -> tuple[str, str]:
    """Возвращает (card_id, orientation). orientation: upright | reversed."""
    card = random.choice(MAJOR_ARCANA)
    orientation = random.choice(["upright", "reversed"])
    return card["id"], orientation


async def get_or_draw_card(
    db: AsyncSession,
    user_id: uuid.UUID,
    target_date: date,
    force: bool = False,
) -> tuple[TarotDraw, bool]:
    """
    Возвращает (запись расклада, reused).
    reused=True — карта уже была вытянута на эту дату и возвращена повторно.
    reused=False — карта вытянута сейчас (или перевытянута с force=True).

    Правила:
      - На одну дату — одна карта (UniqueConstraint в БД).
      - force=False и карта есть -> возвращаем существующую (reused=True).
      - force=False и карты нет   -> тянем новую.
      - force=True  и карта есть  -> удаляем старую, тянем новую.
      - force=True  и карты нет   -> тянем новую.
    """
    existing_stmt = select(TarotDraw).where(
        TarotDraw.user_id == user_id, TarotDraw.date == target_date
    )
    existing = (await db.scalars(existing_stmt)).first()

    if existing is not None and not force:
        return existing, True

    if existing is not None and force:
        await db.delete(existing)
        await db.flush()

    card_id, orientation = _draw_random_card()
    draw = TarotDraw(
        user_id=user_id,
        date=target_date,
        card_id=card_id,
        orientation=orientation,
    )
    db.add(draw)
    await db.flush()
    await db.refresh(draw)
    return draw, False


def enrich_draw(draw: TarotDraw) -> dict:
    """Собирает ответ: данные расклада + карта целиком (name + значения)."""
    card = card_by_id(draw.card_id)
    if card is None:
        # не должно случаться: card_id всегда из MAJOR_ARCANA
        raise HTTPException(status_code=500, detail="Карта не найдена в колоде")
    return {
        "date": draw.date,
        "card": card,
        "orientation": draw.orientation,
        "meaning": (
            card["meaning_upright"]
            if draw.orientation == "upright"
            else card["meaning_reversed"]
        ),
        "reused": False,  # заполнит роут, чтобы сервис не знал про HTTP-семантику
    }