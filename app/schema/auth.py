from typing import Optional
from pydantic import BaseModel
from .user import UserData
from .api_error import APIError


class VerifyNonceRequest(BaseModel):
    message: str
    signature: str


class GenerateNonceRequest(BaseModel):
    wallet_address: str


class NonceData(BaseModel):
    nonce: str


class VerifyNonceData(BaseModel):
    access_token: str | None = None
    user: UserData | None = None


class GenerateNonceResponse(BaseModel):
    data: NonceData | None = None
    message: str
    errors: list[APIError] | None = None


class VerifyNonceResponse(BaseModel):
    data: VerifyNonceData | None = None
    message: str
    errors: list[APIError] | None = None


class UserMeResponse(BaseModel):
    data: UserData | None = None
    message: str
    errors: list[APIError] | None = None


class UpdateUsernameRequest(BaseModel):
    username: str


class GenerateMintSignatureRequest(BaseModel):
    action: str = "MINT"
    contract_address: Optional[str] = None
    uri: Optional[str] = None
    token_id: Optional[int] = None
    recipient: str
    deadline: Optional[int] = None
    nonce: Optional[int] = None


class GenerateMintSignatureData(BaseModel):
    action: str
    contract: str
    recipient: str
    chain_id: int
    nonce: int
    deadline: int
    uri: Optional[str] = None
    token_id: Optional[int] = None
    action_hash: str
    data_hash: str
    message_hash: str
    eth_signed_hash: str
    signature: str
    recovered: str


class GenerateMintSignatureResponse(BaseModel):
    data: GenerateMintSignatureData | None = None
    message: str
    errors: list[APIError] | None = None
