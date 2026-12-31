from typing import TYPE_CHECKING, Optional
from sqlmodel import Field, Relationship
from app.models.base import TimestampModel
from app.utils.ulid import generate_ulid

if TYPE_CHECKING:
    from app.models.user import UserModel


class NonceConnectModel(TimestampModel, table=True):
    __tablename__ = "nonce_connect"

    id: str = Field(default_factory=generate_ulid, primary_key=True)
    nonce: str = Field(unique=True, index=True)
    is_used: bool = Field(default=False)
    user_id: str = Field(foreign_key="users.id", index=True)

    user: Optional["UserModel"] = Relationship(
        back_populates="nonce_connect",
        sa_relationship_kwargs={"uselist": False},
    )
