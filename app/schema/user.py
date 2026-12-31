from datetime import datetime
from typing import Optional
from pydantic import BaseModel
from .api_error import APIError


class UserData(BaseModel):
    id: Optional[str] = None
    username: Optional[str] = None
    wallet_address: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    deleted_at: Optional[datetime] = None


class GetUserResponse(BaseModel):
    data: UserData | None = None
    message: str
    errors: list[APIError] | None = None
