import random


def roll_dice(sides: int = 6) -> dict:
    """
    Бросок кубика. Чистая функция без БД: каждый бросок — новый результат.
    Возвращает значение и грани (для фронта).
    """
    if sides < 2:
        raise ValueError("У кубика должно быть минимум 2 грани")
    return {"value": random.randint(1, sides), "sides": sides}