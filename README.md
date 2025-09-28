# Twitter-clone

Сервис микроблогов Twitter-clone

## Запуск
### Production версия
```bash
docker-compose up --build
```
<p>Сервис будет доступен по адресу: http://localhost:8000</p>
<p>Для тестирования импортируйте в Postman файл "postman/Twitter-clone.postman_collection.json"</p>

<p>⚠️ **Важно**: Файл `.env` включен в репозиторий только для демонстрационных целей.
Он содержит **тестовые/демо-значения** и не является конфиденциальной информацией.</p>

### Основные endpoints:
* POST /api/tweets - Создать твит
* DELETE /api/tweets/{id} - Удалить твит
* POST /api/tweets/{id}/likes - Лайкнуть твит
* DELETE /api/tweets/{id}/likes - Убрать лайк
* GET /api/tweets - Получить ленту твитов
* POST /api/medias - Загрузить медиа
* GET /api/users/me - Получить свой профиль
* GET /api/users/{id} - Получить профиль пользователя
* POST /api/users/{id}/follow - Подписаться на пользователя
* DELETE /api/users/{id}/follow - Отписаться от пользователя

### Структура проекта

```text
app/                             # Основное приложение
├── core/                        # Ядро приложения
│   ├── __init__.py
│   ├── config.py                # Конфигурация
│   ├── database.py              # Настройка БД
│   └── dependencies.py          # Зависимости
├── models/                      # SQLAlchemy модели
│   ├── __init__.py
│   ├── user_model.py            # Модель пользователя
│   ├── tweet_model.py           # Модель твита
│   ├── media_model.py           # Модель медиа
│   ├── like_model.py            # Модель лайков
│   └── follow_model.py          # Модель подписок
├── routes/                      # API endpoints
│   ├── __init__.py
│   ├── user_routes.py           # Роуты пользователей
│   ├── tweet_routes.py          # Роуты твитов
│   └── media_routes.py          # Роуты медиа
├── schemas/                     # Pydantic схемы
│   ├── __init__.py
│   ├── user_schema.py           # Схемы пользователей
│   ├── tweet_schema.py          # Схемы твитов
│   └── media_schema.py          # Схемы медиа
└── main.py                      # Точка входа

tests/                           # Тесты
├── __init__.py
├── conftest.py                  # Фикстуры pytest
├── test_users.py                # Тесты пользователей
├── test_tweets.py               # Тесты твитов
├── test_media.py                # Тесты медиа
└── test_dependencies.py         # Тесты зависимостей

docker-compose.yml               # Production конфигурация
docker-compose.dev.yml           # Development конфигурация
Dockerfile                       # Production Dockerfile
Dockerfile.dev                   # Development Dockerfile
requirements.txt                 # Production зависимости
requirements.dev.txt             # Development зависимости
.env.prod                        # Production переменные
.env.dev                         # Development переменные
README.md                        # Документация



