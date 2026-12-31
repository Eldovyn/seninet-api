from fastapi import APIRouter, status, Response
from app.configs.database import SessionDep
from app.schema import GetUserResponse
from app.controller import UserController

user_router = APIRouter(
    prefix="/users",
    tags=["Users"],
)
user_controller = UserController()


@user_router.get(
    "/{wallet_address}",
    status_code=status.HTTP_200_OK,
    response_model=GetUserResponse,
)
async def get_user_by_wallet_address(
    wallet_address: str,
    response: Response,
    session: SessionDep,
):
    return await user_controller.get_user_by_wallet_address(
        wallet_address, response, session
    )