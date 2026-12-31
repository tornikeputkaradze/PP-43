from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from models.user import User
from repositories.user_repository import UserRepository
from schemas.user import UserCreate, UserUpdate


class UserService:
    def __init__(self, repository: UserRepository):
        self.repository = repository

    async def get_users(self, limit: int, offset: int) -> list[User]:
        return await self.repository.get_all(limit, offset)

    async def get_user(self, user_id: int) -> User:
        user = await self.repository.get_by_id(user_id)
        if user is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "მომხმარებელი ვერ მოიძებნა")
        return user

    async def create_user(self, data: UserCreate) -> User:
        await self._check_email_is_free(data.email)
        return await self.repository.create(data.model_dump())

    async def update_user(self, user_id: int, data: UserUpdate) -> User:
        user = await self.get_user(user_id)
        if data.email is not None and data.email != user.email:
            await self._check_email_is_free(data.email)
        return await self.repository.update(user, data.model_dump(exclude_none=True))

    async def delete_user(self, user_id: int) -> None:
        user = await self.get_user(user_id)
        await self.repository.delete(user)

    async def _check_email_is_free(self, email: str) -> None:
        if await self.repository.get_by_email(email) is not None:
            raise HTTPException(status.HTTP_409_CONFLICT, "ეს email უკვე დაკავებულია")


async def get_user_service(db: AsyncSession = Depends(get_db)) -> UserService:
    return UserService(UserRepository(db))
