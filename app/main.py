from fastapi import FastAPI
from sqlalchemy import select

from app.core.database import Base, async_session, engine
from app.models import user_model
from app.routes import media_routes, tweet_routes, user_routes

app = FastAPI(
    title="Twitter Clone",
    version="1.0.0",
    description="""
    Сервис микроблогов - аналог Twitter.

    Возможности:
    - Создание и удаление твитов
    - Лайки твитов
    - Загрузка медиа
    - Подписки на пользователей
    - Просмотр профилей
    """,
)

app.include_router(user_routes.router)
app.include_router(tweet_routes.router)
app.include_router(media_routes.router)


async def create_initial_data():
    async with async_session() as session:
        result = await session.execute(select(user_model.User))
        users = result.scalars().all()

        if not users:
            user_1 = user_model.User(name="User_1", api_key="test")
            user_2 = user_model.User(name="User_2", api_key="123")

            session.add_all([user_1, user_2])
            await session.commit()


@app.on_event("startup")
async def on_startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await create_initial_data()
