from typing import TYPE_CHECKING
from sqlmodel import Field, Relationship
from app.utils.ulid import generate_ulid
from app.models.base import TimestampModel

if TYPE_CHECKING:
    from app.models.nonce_connect import NonceConnectModel


class UserModel(TimestampModel, table=True):
    __tablename__ = "users"

    id: str = Field(default_factory=generate_ulid, primary_key=True)
    username: str = Field(unique=True, nullable=True)
    wallet_address: str = Field(unique=True, index=True)

    nonce_connect: list["NonceConnectModel"] = Relationship(
        back_populates="user",
        sa_relationship_kwargs={
            "cascade": "all, delete-orphan",
        },
    )
