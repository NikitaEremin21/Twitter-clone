from fastapi import Header, HTTPException
from sqlalchemy import select

from app.core.database import async_session
from app.models.user_model import User


async def get_current_user(api_key: str = Header(...)):
    async with async_session() as session:
        result = await session.execute(select(User).where(User.api_key == api_key))
        user = result.scalar_one_or_none()
        if not user:
            raise HTTPException(status_code=401, detail="Invalid API key")
        return user


async def get_db():
    async with async_session() as session:
        yield session
