from fastapi import HTTPException, Security, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.schema import UserMeResponse

bearer_scheme = HTTPBearer(auto_error=False)


async def verify_authentication(
    credentials: HTTPAuthorizationCredentials | None = Security(bearer_scheme),
) -> dict:
    from app.utils import verify_jwt

    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=UserMeResponse(
                data=None,
                message="Missing authentication token",
                errors=None,
            ).model_dump(),
        )

    payload = verify_jwt(credentials.credentials)

    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=UserMeResponse(
                data=None,
                message="Token tidak valid",
                errors=None,
            ).model_dump(),
        )

    return payload
