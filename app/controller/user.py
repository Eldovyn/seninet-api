from fastapi import Response, status
from app.configs import SessionDep
from app.schema import UserData, GetUserResponse
from app.database import UserDatabase


class UserController:
    def __init__(self):
        self.user_database = UserDatabase()

    async def get_user_by_wallet_address(
        self,
        wallet_address: str,
        response: Response,
        session: SessionDep,
    ):
        user = await self.user_database.get_user_by_wallet_address(
            wallet_address, session
        )

        if user is None:
            response.status_code = status.HTTP_404_NOT_FOUND
            return GetUserResponse(
                data=None,
                message="User tidak ditemukan",
                errors=None,
            )

        return GetUserResponse(
            data=UserData(**user.model_dump()),
            message="Data user berhasil diambil",
            errors=None,
        )