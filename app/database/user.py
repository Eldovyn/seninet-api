from sqlmodel import select
from app.configs.database import SessionDep
from app.models import UserModel


class UserDatabase:
    @staticmethod
    async def get_user_by_id(user_id: str, session: SessionDep) -> UserModel | None:
        result = await session.exec(select(UserModel).where(UserModel.id == user_id))
        return result.first()

    @staticmethod
    async def get_user_by_wallet_address(
        wallet_address: str, session: SessionDep
    ) -> UserModel | None:
        result = await session.exec(
            select(UserModel).where(UserModel.wallet_address == wallet_address)
        )
        return result.first()

    @staticmethod
    async def update_username(user_id: str, new_username: str, session: SessionDep) -> UserModel | None:
        user = await session.get(UserModel, user_id)
        if user is None:
            return None
        user.username = new_username
        await session.commit()
        await session.refresh(user)
        return user