from __future__ import annotations

import hashlib
from datetime import date
from backend.services.tarot_deck import MAJOR_ARCANA

# ==================== ЗОДИАК ====================
# Даты НАЧАЛА знаков (включительно). Козерог обрабатывается отдельно,
# т.к. пересекает границу года
_ZODIAC_BOUNDARIES: list[tuple[int, int, str]] = [
    (1, 22, "Козерог"),  # до 19 января — Козерог
    (2, 20, "Водолей"),
    (3, 19, "Рыбы"),
    (4, 21, "Овен"),
    (5, 20, "Телец"),
    (6, 21, "Близнецы"),
    (7, 22, "Рак"),
    (8, 23, "Лев"),
    (9, 23, "Дева"),
    (10, 23, "Весы"),
    (11, 23, "Скорпион"),
    (12, 22, "Стрелец"),
]


def zodiac_sign(birth_date: date) -> str:
    """
    Знак зодиака по дате рождения.
    Границы: знак начинается в (месяц, день) из _ZODIAC_BOUNDARIES.
    Козерог «пересекает» год — обрабатываем отдельно.
    """
    month, day = birth_date.month, birth_date.day

    # Козерог: 22 декабря — 19 января
    if (month == 12 and day >= 22) or (month == 1 and day <= 19):
        return "Козерог"

    # Остальные — ищем последнюю границу, которая <= нашей даты
    current = "Козерог"
    for m, d, name in _ZODIAC_BOUNDARIES:
        if (month, day) >= (m, d):
            current = name
        else:
            break
    return current


def calculate_age(birth_date: date, on_date: date | None = None) -> int:
    """Полных лет на указанную дату (по умолчанию — сегодня)."""
    on_date = on_date or date.today()
    years = on_date.year - birth_date.year
    if (on_date.month, on_date.day) < (birth_date.month, birth_date.day):
        years -= 1
    return years


# ==================== ГЕНЕРАЦИЯ ТЕКСТОВ ====================

_WEEKDAYS = [
    "понедельник", "вторник", "среда", "четверг",
    "пятница", "суббота", "воскресенье",
]
# 5 настроений
_MOODS = ["спокойный", "энергичный", "задумчивый", "деловой", "творческий"]
# 5 сфер внимания
_FOCUS = ["работу", "отношения", "здоровье", "финансы", "обучение"]
# 5 советов
_ADVICE = [
    "Не торопитесь с выводами.",
    "Доверьтесь интуиции.",
    "Сфокусируйтесь на одной задаче.",
    "Сделайте паузу и отдохните.",
    "Обсудите планы с близкими.",
]
_SETTING_TONES = [
    "тихий и сосредоточенный",
    "лёгкий и подвижный",
    "деловой и собранный",
    "творческий и свободный",
    "бережный к себе",
]

def _stable_pick(seed: str, items: list[str]) -> str:
    """Детерминированный выбор из списка по строковому seed"""
    h = int(hashlib.sha256(seed.encode("utf-8")).hexdigest(), 16)
    return items[h % len(items)]


def daily_horoscope(target: date, sign: str) -> str:
    """
    Гороскоп» на дату. Собирается из частей:
    день недели + число + настроение + фокус + совет.
    Комбинаций ~7*5*5*5 = 875, при этом дата явно видна в тексте.
    """
    weekday = _WEEKDAYS[target.weekday()]
    mood = _stable_pick(f"mood:{target.isoformat()}:{sign}", _MOODS)
    focus = _stable_pick(f"focus:{target.isoformat()}:{sign}", _FOCUS)
    advice = _stable_pick(f"advice:{target.isoformat()}:{sign}", _ADVICE)
    return (
        f"{weekday.capitalize()}, {target.day} числа — {mood} день. "
        f"Уделите внимание {focus}. {advice}"
    )

# тон + день недели, 5×7 = 35 вариантов
def daily_setting(target: date, sign: str) -> str:
    """Установка дня — тон зависит от даты и знака"""
    weekday = _WEEKDAYS[target.weekday()]
    tone = _stable_pick(f"tone:{target.isoformat()}:{sign}", _SETTING_TONES)
    return f"Установка на {weekday}: {tone} настрой."

_CARD_NAMES = [c["name"] for c in MAJOR_ARCANA]

def daily_tarot_hint(target: date, sign: str) -> str:
    """Аркан дня """
    return _stable_pick(f"tarot:{target.isoformat()}:{sign}", _CARD_NAMES)
