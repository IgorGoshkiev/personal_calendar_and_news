# personal_calendar_and_news

## Стек

- **Backend:** FastAPI, SQLAlchemy 2.0 (async), asyncpg, Alembic, Pydantic v2
- **БД:** PostgreSQL 16 (Docker)
- **Frontend:** Vue 3 + Vite + TypeScript, Pinia (4 стора), Vue Router, Tailwind CSS v4
- **Внешние сервисы:** GNews API (опционально), RSS (TechCrunch, BBC), sample-данные
- **Календарь:** `@vuepic/vue-datepicker` (inline)
- **Анимации:** CSS (переворот карты Таро, тряска кубика)

### Структура проекта

```text
backend/
├── api/            # HTTP-роуты (тонкие, без логики)
├── services/       # бизнес-логика + запросы к БД
├── models/         # SQLAlchemy-модели
├── schemas/        # Pydantic-схемы
├── exceptions/     # доменные исключения
├── alembic/        # миграции
├── data/           # sample-новости (fallback)
├── db/             # seed фиксированного пользователя
├── config.py       # настройки из .env
├── database.py     # engine + session
└── main.py         # FastAPI app

frontend/
├── src/
│   ├── api/        # тонкий fetch-клиент + типы
│   ├── stores/     # Pinia: user, calendar, habits, news, entertainment
│   ├── composables/# useProfileForm
│   ├── components/ # layout, tiles, ui
│   ├── views/      # DashboardView, ProfileView, HabitHistoryView
│   └── router/     # /, /profile, /habits/:id/history
```

> Адаптационная логика находится в `services/adaptation.py`; веса рассчитываются на основе записей like/dislike из `NewsInteraction` и сохраняются в `Preference`. Сброс осуществляется через эндпоинт. Модели разделены по доменам для облегчения расширения.

## Быстрый старт

### 1. Поднять БД

```bash
docker compose up -d
```

### 2. Настроить окружение

```bash
cp .env.example .env
cp frontend/.env.example frontend/.env
```

В `.env` при необходимости поправить `DATABASE_URL`, `GNEWS_API_KEY` (можно оставить пустым — сработает RSS/sample).

### 3. Установить зависимости

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Применить миграции

```bash
alembic upgrade head
```

### 5. Запуск backend

```bash
uvicorn backend.main:app --reload --port 8001
```

Документация: http://localhost:8001/docs

### 6. Запустить frontend

```bash
cd frontend
npm install
npm run dev
```

### Adminer

http://localhost:8080 → System: PostgreSQL, Server: postgres, Username: calendar, Password: calendar_password, Database: calendar_db

## Что реализовано (по заданию)

### Профиль

- Дата рождения, интересы (теги с подсказками, нормализация: trim/lower/дедуп).
- Возраст и знак зодиака рассчитываются из даты рождения.
- Валидация: дата не в будущем, не раньше 1900.
- `GET /profile`, `PUT /profile`.

### Календарь и привычки

- Выбор даты (модалка с inline-календарём), навигация ‹ › + «Сегодня».
- Привычки: создание (с эмодзи-пикером), отметка выполнения (toggle), счётчик N / M.
- Отметка привязана к выбранному дню: `POST /habits/{id}/toggle?date=YYYY-MM-DD`.
- При смене дня — чекбоксы перезагружаются под новую дату.
- История: `GET /habits/history?date_from=&date_to=`, сетка 7/30 дней, сводка «выполнено N из M».
- Страница `/habits/:id/history`.

### Развлечения

- Установка дня, гороскоп, аркан дня — детерминированно от даты и знака.
- Таро: 22 старших аркана, ориентация (прямая/перевёрнутая), значение.
  - Правило: одна карта на дату (`UniqueConstraint(user_id, date)`).
  - Повторный вызов без `force` → та же карта с `reused: true`.
  - `?force=true` → перевытянуть (старая заменяется).
- Кубик: бросок 1–6, история не сохраняется (повторный бросок — естественное действие).
- Дисклеймеры: гороскоп/установка/Таро/кубик — развлекательный контент.

### Новости

- Реальные новости: GNews → RSS → sample (каскадный fallback).
- Название, источник, ссылка, описание, дата.
- Учёт профиля и интересов при подборе.
- Объяснение причины выбора: `reasons` (человекочитаемо) + `score` у каждой статьи.
- Адаптация по like/dislike.
- Смена интересов → пересчёт подборки (веса сбрасываются).
- Сброс адаптации: `POST /profile/adaptation/reset`.
- Сообщение о недоступности источника: `provider` (`gnews` | `rss` | `sample`), `from_cache`.

### Persistence

- Профиль, привычки, отметки, реакции, веса адаптации — в PostgreSQL.
- Перезагрузка страницы / рестарт backend — данные на месте.

### Интерфейс

- Плиточный кабинет: профиль, календарь, привычки, развлечения, новости.
- Адаптив: широкий (3 колонки) → средний (2) → узкий (1).
- Состояния загрузки (`LoadingSpinner`), пусто, ошибки (`ErrorBanner` с «Повторить»).
- Понятные действия: после каждого клика видно, что произошло.

## Ключевые решения

### Один пользователь без auth

Фиксированный UUID (`00000000-0000-0000-0000-000000000001`), создаётся при старте (`backend/db/seed.py`). `get_current_user_id()` вынесен в dependency — позже легко заменить на JWT.

### Даты — ISO 8601 (YYYY-MM-DD)

Отметка привычки относится к конкретному дню, а не к `created_at`:
`POST /habits/{id}/toggle?date=2025-08-23`. На фронте дата конвертируется через локальные `getFullYear/getMonth/getDate` (а не `toISOString`), чтобы не было UTC-сдвига на день.

### Детерминизм vs случайность

- `GET /calendar/{date}` — детерминирован: один день + знак → один текст.
- `POST /entertainment/tarot` — случаен: пользователь действует.
- `POST /entertainment/dice` — случаен, без истории.

### Таро: одна карта на дату

Гарантируется `UniqueConstraint(user_id, date)` в БД. `force=true` удаляет старую запись и создаёт новую.

### Слои api / services / models

`api/*.py` — приём запроса, вызов сервиса, сборка схемы.
`services/*.py` — логика и запросы к БД. `models/*.py` — схема БД.

### Новости: каскадный fallback

Один провайдер означал бы: нет ключа/лимит — нет новостей. Три уровня:
GNews (ключ, лимит 100/день) → RSS (без ключа, английский) → sample
(локальный JSON, 10 статей). `GET /news` никогда не вернёт пустоту.

### In-memory кэш новостей

TTL 15 минут (`NEWS_CACHE_TTL_SECONDS`). Ключ — `(query, limit)`.
После `POST /news/feedback` кэш инвалидируется. Redis для тестового — лишняя инфраструктура.

## Адаптация новостей

### Начальные веса

| Вес | Значение | Что значит |
|-----|----------|------------|
| `interest_match` | 0.6 | совпадение с интересами |
| `source_bonus` | 0.1 | бонус источнику, который лайкали |
| `recency` | 0.2 | свежесть статьи |
| `penalty_dislike` | 0.4 | штраф за неинтересное |

### Сигналы

- like → `interest_match` +0.05, `source_bonus` +0.02 (clamp 0…1)
- dislike → `penalty_dislike` +0.05, `interest_match` −0.02 (clamp 0.1…1)
- повторный like/dislike на ту же статью — веса не меняются (защита от накрутки)
- смена интересов → сброс к дефолтам (старые сигналы неактуальны)

### Где хранится

- `users.adaptation_weights` (JSONB) — текущие веса.
- `news_feedback.weights_after` — снимок весов после каждого сигнала.
- История: `GET /profile/adaptation` (последние 50 сигналов).

### Сброс

`POST /profile/adaptation/reset` — веса к дефолтам, история сохраняется.

### Какие данные повлияли

В `GET /news` у каждой статьи: `score` (число), `reasons` (список строк,
например `["совпадает с интересами: tech", "свежая статья"]`).
`adaptation_weights` в ответе — веса, с которыми считался `score`.

### Ограничения адаптации

- Смена реакции like → dislike применяет новый сигнал без отката старого (упрощение MVP).
- `penalty_dislike` влияет косвенно (через `interest_match`), прямой штраф по темам из disliked-статей не реализован.

## Новости: провайдеры и fallback

- **GNews** — если задан `GNEWS_API_KEY` и `NEWS_PROVIDER = auto/gnews`.
  Бесплатный тариф: 100 запросов/день, задержка ~12 ч, история 30 дней,
  обрезанное содержимое. Ключ: https://gnews.io/.
- **RSS** — резерв без ключа (TechCrunch, BBC World). Свежие заголовки,
  на английском, без полного текста.
- **Sample** — `backend/data/news_sample.json` (10 статей). Если внешние
  источники недоступны.
- `provider` в ответе: `gnews` | `rss` | `sample`. `from_cache`: true/false.

## Скриншоты

| Экран | Скриншот |
|-------|----------|
| Дашборд (широкий) | https://docs/screenshots/01-dashboard-wide.png |
| Дашборд (узкий) | https://docs/screenshots/02-dashboard-narrow.png |
| Профиль | https://docs/screenshots/03-profile.png |
| Календарь (модалка) | https://docs/screenshots/04-calendar-modal.png |
| История привычки | https://docs/screenshots/05-habits-history.png |
| Развлечения (Таро) | https://docs/screenshots/06-tarot.png |
| Новости | https://docs/screenshots/07-news.png |

## Известные ограничения

- Один пользователь, без аутентификации.
- Гороскоп/установка — локальные шаблоны, не внешний API.
- Колода Таро — 22 старших аркана (упрощённая), без младших.
- Новости на английском (RSS) или с задержкой ~12 ч (GNews free).
- Кэш новостей в памяти — при перезапуске backend сбрасывается.
- Смена реакции like → dislike не откатывает старый сигнал.
- `penalty_dislike` влияет косвенно.
- История привычки — только просмотр (клик по ячейкам не переключает отметку).
- Docker-образ для backend не собирается (backend запускается локально через uvicorn); `docker-compose.yml` поднимает только БД + Adminer.