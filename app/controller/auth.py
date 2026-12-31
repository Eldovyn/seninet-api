from fastapi import Response, status, Depends, HTTPException
from urllib.parse import urlparse
from app.configs import SessionDep, settings
from app.schema import (
    GenerateNonceRequest,
    GenerateNonceResponse,
    NonceData,
    UserData,
    VerifyNonceData,
    VerifyNonceRequest,
    VerifyNonceResponse,
    UserMeResponse,
    UpdateUsernameRequest,
    GenerateMintSignatureRequest,
    GenerateMintSignatureResponse,
    GenerateMintSignatureData,
)
from app.utils import create_access_token, verify_authentication
from app.utils import build_mint_signature
from app.database import NonceConnectDatabase, UserDatabase
import secrets
from siwe import SiweMessage


class AuthController:
    def __init__(self):
        self.nonce_connect_database = NonceConnectDatabase()
        self.user_database = UserDatabase()

    async def user_me(
        self,
        response: Response,
        session: SessionDep,
        current_user: dict = Depends(verify_authentication),
    ):
        user_id = current_user.get("sub")
        user_data = (
            await self.user_database.get_user_by_id(user_id, session)
            if user_id
            else None
        )

        if user_data is None:
            response.status_code = status.HTTP_401_UNAUTHORIZED
            return UserMeResponse(
                data=None,
                message="Token tidak valid",
                errors=None,
            )
        return UserMeResponse(
            data=UserData(
                **user_data.model_dump(),
            ),
            message="Data user berhasil diambil",
            errors=None,
        )

    async def update_username(
        self,
        request: UpdateUsernameRequest,
        response: Response,
        session: SessionDep,
        current_user: dict = Depends(verify_authentication),
    ):
        user_id = current_user.get("sub")
        if not user_id:
            response.status_code = status.HTTP_401_UNAUTHORIZED
            return UserMeResponse(data=None, message="Token tidak valid", errors=None)

        user = await self.user_database.update_username(
            user_id, request.username, session
        )
        if user is None:
            response.status_code = status.HTTP_401_UNAUTHORIZED
            return UserMeResponse(data=None, message="Token tidak valid", errors=None)

        return UserMeResponse(
            data=UserData(
                id=user.id,
                username=user.username,
                wallet_address=user.wallet_address,
                created_at=user.created_at,
                updated_at=user.updated_at,
                deleted_at=user.deleted_at,
            ),
            message="Username berhasil diupdate",
            errors=None,
        )

    async def verify_nonce(
        self, request: VerifyNonceRequest, response: Response, session: SessionDep
    ):
        try:
            siwe_message = SiweMessage.from_message(request.message)

            wallet_address = siwe_message.address

            nonce = siwe_message.nonce

            nonce_connect = await self.nonce_connect_database.get_nonce_by_address(
                wallet_address, nonce, session
            )

            if nonce_connect is None:
                response.status_code = status.HTTP_401_UNAUTHORIZED
                return VerifyNonceResponse(
                    data=None,
                    message="Nonce tidak valid",
                    errors=None,
                )

            if siwe_message.uri != settings.web_url:
                response.status_code = status.HTTP_401_UNAUTHORIZED
                return VerifyNonceResponse(
                    data=None,
                    message="Nonce tidak valid",
                    errors=None,
                )

            if siwe_message.chain_id != int(settings.chain_id):
                response.status_code = status.HTTP_401_UNAUTHORIZED
                return VerifyNonceResponse(
                    data=None,
                    message="Nonce tidak valid",
                    errors=None,
                )

            siwe_message.verify(
                signature=request.signature,
                domain=urlparse(settings.web_url).hostname,
                nonce=nonce_connect.nonce,
            )

            response.status_code = status.HTTP_201_CREATED

            user = nonce_connect.user

            access_token = create_access_token(f"{user.id}")

            await self.nonce_connect_database.mark_nonce_as_used(
                f"{user.id}", nonce, session
            )

            return VerifyNonceResponse(
                data=VerifyNonceData(
                    access_token=access_token,
                    user=UserData(
                        id=user.id,
                        username=user.username,
                        wallet_address=user.wallet_address,
                        created_at=user.created_at,
                        updated_at=user.updated_at,
                        deleted_at=user.deleted_at,
                    ),
                ),
                message="Verifikasi nonce berhasil",
                errors=None,
            )

        except Exception as exc:
            response.status_code = status.HTTP_401_UNAUTHORIZED
            return VerifyNonceResponse(
                data=None,
                message=str(exc),
                errors=None,
            )

    async def generate_nonce(
        self, request: GenerateNonceRequest, response: Response, session: SessionDep
    ):
        nonce = secrets.token_hex(32)
        result = await self.nonce_connect_database.insert_nonce(
            request.wallet_address, nonce, session
        )

        response.status_code = status.HTTP_201_CREATED

        return GenerateNonceResponse(
            data=NonceData(nonce=result.nonce),
            message="Nonce berhasil dibuat",
            errors=None,
        )

    async def generate_mint_signature(
        self,
        request: GenerateMintSignatureRequest,
        response: Response,
        session: SessionDep,
        current_user: dict = Depends(verify_authentication),
    ):
        user_id = current_user.get("sub")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token tidak valid",
            )

        user = await self.user_database.get_user_by_id(user_id, session)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token tidak valid",
            )

        if not user.username or not user.username.strip():
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="username belum terisi",
            )

        contract_address = request.contract_address or settings.contract_address
        if not contract_address:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="CONTRACT_ADDRESS belum dikonfigurasi.",
            )

        private_key = settings.private_key_signer
        if not private_key:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="PRIVATE_KEY_SIGNER belum dikonfigurasi.",
            )

        mint_signer = settings.public_key_signer
        if not mint_signer:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="PUBLIC_KEY_SIGNER belum dikonfigurasi.",
            )

        try:
            result = build_mint_signature(
                action=request.action,
                recipient=request.recipient,
                uri=request.uri,
                token_id=request.token_id,
                deadline=request.deadline,
                nonce=request.nonce,
                contract_address=contract_address,
                chain_id=int(settings.chain_id),
                private_key=private_key,
                mint_signer=mint_signer,
            )
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(exc),
            )

        response.status_code = status.HTTP_200_OK
        return GenerateMintSignatureResponse(
            data=GenerateMintSignatureData(**result),
            message="Signature berhasil dibuat",
            errors=None,
        )
