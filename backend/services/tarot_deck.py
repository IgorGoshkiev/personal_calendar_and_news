"""
Упрощённая колода Таро: 22 старших аркана.
Один источник правды — используется и для аркана дня (astrology.py),
и для вытягивания карты пользователем (services/tarot.py).
"""

MAJOR_ARCANA: list[dict] = [
    {"id": "fool",            "name": "Шут",              "meaning_upright": "Новые начинания, спонтанность, вера в лучшее",             "meaning_reversed": "Безрассудство, страх сделать первый шаг"},
    {"id": "magician",        "name": "Маг",              "meaning_upright": "Воля, концентрация, реализация идей",                       "meaning_reversed": "Манипуляции, неиспользованный потенциал"},
    {"id": "high_priestess",  "name": "Верховная Жрица",  "meaning_upright": "Интуиция, тайное знание, внутренний голос",                 "meaning_reversed": "Игнорирование интуиции, скрытность"},
    {"id": "empress",         "name": "Императрица",      "meaning_upright": "Плодородие, забота, творчество",                            "meaning_reversed": "Зависимость, творческий застой"},
    {"id": "emperor",         "name": "Император",        "meaning_upright": "Структура, авторитет, порядок",                             "meaning_reversed": "Тирания, потеря контроля"},
    {"id": "hierophant",      "name": "Иерофант",         "meaning_upright": "Традиции, наставничество, обучение",                        "meaning_reversed": "Догматизм, бунт против правил"},
    {"id": "lovers",          "name": "Влюблённые",       "meaning_upright": "Выбор, союз, гармония",                                     "meaning_reversed": "Разлад, неверный выбор"},
    {"id": "chariot",         "name": "Колесница",        "meaning_upright": "Движение, победа, целеустремлённость",                      "meaning_reversed": "Застой, потеря направления"},
    {"id": "strength",        "name": "Сила",             "meaning_upright": "Мужество, терпение, внутренняя сила",                       "meaning_reversed": "Сомнения, слабость духа"},
    {"id": "hermit",          "name": "Отшельник",        "meaning_upright": "Уединение, поиск истины, самоанализ",                       "meaning_reversed": "Изоляция, одиночество"},
    {"id": "wheel",           "name": "Колесо Фортуны",   "meaning_upright": "Перемены, судьба, новый цикл",                              "meaning_reversed": "Неудача, сопротивление переменам"},
    {"id": "justice",         "name": "Справедливость",   "meaning_upright": "Баланс, истина, ответственность",                           "meaning_reversed": "Несправедливость, предвзятость"},
    {"id": "hanged_man",      "name": "Повешенный",       "meaning_upright": "Пауза, новый взгляд, жертва",                               "meaning_reversed": "Тщетное ожидание, застой"},
    {"id": "death",           "name": "Смерть",           "meaning_upright": "Завершение, трансформация, обновление",                     "meaning_reversed": "Страх перемен, цепляние за прошлое"},
    {"id": "temperance",      "name": "Умеренность",      "meaning_upright": "Гармония, баланс, исцеление",                               "meaning_reversed": "Дисбаланс, излишества"},
    {"id": "devil",           "name": "Дьявол",           "meaning_upright": "Соблазн, зависимость, материальные привязанности",          "meaning_reversed": "Освобождение, разрыв оков"},
    {"id": "tower",           "name": "Башня",            "meaning_upright": "Резкие перемены, разрушение старого, прозрение",            "meaning_reversed": "Отсрочка краха, страх перемен"},
    {"id": "star",            "name": "Звезда",           "meaning_upright": "Надежда, вдохновение, исцеление",                           "meaning_reversed": "Разочарование, потеря веры"},
    {"id": "moon",            "name": "Луна",             "meaning_upright": "Иллюзии, подсознание, неясность",                           "meaning_reversed": "Прояснение, выход из тумана"},
    {"id": "sun",             "name": "Солнце",           "meaning_upright": "Радость, успех, жизненная энергия",                         "meaning_reversed": "Временные трудности, уныние"},
    {"id": "judgement",       "name": "Суд",              "meaning_upright": "Пробуждение, переоценка, призвание",                        "meaning_reversed": "Сомнения, откладывание решения"},
    {"id": "world",           "name": "Мир",              "meaning_upright": "Завершение цикла, целостность, успех",                      "meaning_reversed": "Незавершённость, задержка финала"},
]


def card_by_id(card_id: str) -> dict | None:
    return next((c for c in MAJOR_ARCANA if c["id"] == card_id), None)