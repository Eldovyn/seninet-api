from pydantic import BaseModel


class APIError(BaseModel):
    key: str
    value: str
