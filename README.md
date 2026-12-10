# personal_calendar_and_news

### Бэкенд разделён на:
 * models (хранение данных), 
 * schemas (валидация запросов/ответов),  
 * routers (маршрутизация), 
 * services (бизнес-логика). 
##### Адаптационная логика находится в services/adaptation.py; веса рассчитываются на основе записей like/dislike из NewsInteraction и сохраняются в Preference; 
##### Зброс осуществляется через эндпоинт. 
##### Модели разделены по доменам для облегчения расширения.


Как зайти в Adminer: http://localhost:8080 → System: PostgreSQL, Server: postgres, Username: calendar, Password: calendar_password, Database: calendar_db

alembic revision --autogenerate -m "initial: users, habits, news_feedback, tarot_draws"
alembic upgrade head

Запуск uvicorn backend.main:app --reload --port 8001
Докумнтация http://localhost:8001/docs 
