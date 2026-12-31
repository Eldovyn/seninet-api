from sqlalchemy.orm import selectinload
from sqlmodel import select
from app.configs.database import SessionDep
from app.models import NonceConnectModel, UserModel


class NonceConnectDatabase:
    @staticmethod
    async def delete_nonce_by_address(
        wallet_address: str, nonce: str, session: SessionDep
    ) -> NonceConnectModel:
        result = await session.exec(
            select(NonceConnectModel)
            .join(UserModel)
            .where(
                UserModel.wallet_address == wallet_address,
                NonceConnectModel.nonce == nonce,
            )
        )
        nonce_connect = result.first()

        if nonce_connect is None:
            return None

        await session.delete(nonce_connect)
        await session.commit()
        return nonce_connect

    @staticmethod
    async def get_nonce_by_address(
        wallet_address: str, nonce: str, session: SessionDep
    ) -> NonceConnectModel:
        result = await session.exec(
            select(NonceConnectModel)
            .options(selectinload(NonceConnectModel.user))
            .join(UserModel)
            .where(
                UserModel.wallet_address == wallet_address,
                NonceConnectModel.nonce == nonce,
            )
        )
        return result.first()

    @staticmethod
    async def insert_nonce(
        wallet_address: str, nonce: str, session: SessionDep
    ) -> NonceConnectModel:
        # 1. Cek apakah wallet address sudah terdaftar di table users
        result = await session.exec(
            select(UserModel).where(UserModel.wallet_address == wallet_address)
        )
        user = result.first()

        # 2. Kalau belum ada, insert user baru dengan wallet address tsb
        if user is None:
            user = UserModel(wallet_address=wallet_address)
            session.add(user)
            await session.flush()  # ambil user.id tanpa commit dulu

        # 3. Insert nonce baru untuk user tersebut (satu user bisa punya banyak nonce)
        nonce_connect = NonceConnectModel(nonce=nonce, user_id=user.id)
        session.add(nonce_connect)

        await session.commit()
        await session.refresh(nonce_connect)
        return nonce_connect

    @staticmethod
    async def mark_nonce_as_used(
        user_id: str, nonce: str, session: SessionDep
    ) -> NonceConnectModel:
        result = await session.exec(
            select(NonceConnectModel).where(
                NonceConnectModel.user_id == user_id,
                NonceConnectModel.nonce == nonce,
            )
        )
        nonce_connect = result.first()

        if nonce_connect is None:
            return None

        nonce_connect.is_used = True
        session.add(nonce_connect)
        await session.commit()
        await session.refresh(nonce_connect)
        return nonce_connect
