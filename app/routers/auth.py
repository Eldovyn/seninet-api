from fastapi import APIRouter, status, Response, Depends
from app.configs.database import SessionDep
from app.schema import (
    GenerateNonceResponse,
    GenerateNonceRequest,
    VerifyNonceRequest,
    VerifyNonceResponse,
    UserMeResponse,
    UpdateUsernameRequest,
    GenerateMintSignatureRequest,
    GenerateMintSignatureResponse,
)
from app.controller import AuthController
from app.utils import verify_authentication

auth_router = APIRouter(
    prefix="/auth",
    tags=["Auth"],
)
auth_controller = AuthController()


@auth_router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=GenerateNonceResponse,
)
async def create_nonce(
    request: GenerateNonceRequest, response: Response, session: SessionDep
):
    return await auth_controller.generate_nonce(request, response, session)


@auth_router.post(
    "/verify",
    status_code=status.HTTP_200_OK,
    response_model=VerifyNonceResponse,
)
async def verify_nonce(
    request: VerifyNonceRequest, response: Response, session: SessionDep
):
    return await auth_controller.verify_nonce(request, response, session)


@auth_router.get(
    "/@me",
    status_code=status.HTTP_200_OK,
    response_model=UserMeResponse,
)
async def user_me(
    response: Response,
    session: SessionDep,
    current_user: dict = Depends(verify_authentication),
):
    return await auth_controller.user_me(response, session, current_user)


@auth_router.patch(
    "/@me",
    status_code=status.HTTP_200_OK,
    response_model=UserMeResponse,
)
async def update_username(
    request: UpdateUsernameRequest,
    response: Response,
    session: SessionDep,
    current_user: dict = Depends(verify_authentication),
):
    return await auth_controller.update_username(request, response, session, current_user)


@auth_router.post(
    "/mint-signature",
    status_code=status.HTTP_200_OK,
    response_model=GenerateMintSignatureResponse,
)
async def generate_mint_signature(
    request: GenerateMintSignatureRequest,
    response: Response,
    session: SessionDep,
    current_user: dict = Depends(verify_authentication),
):
    return await auth_controller.generate_mint_signature(
        request, response, session, current_user
    )
