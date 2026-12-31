import jwt
from app.configs import settings


def create_access_token(user_id: str) -> str:
    payload = {
        "sub": user_id,
        "user_id": user_id,
    }

    return jwt.encode(
        payload,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )


def verify_jwt(token: str) -> dict | None:
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )

        return payload

    except jwt.InvalidTokenError:
        return None