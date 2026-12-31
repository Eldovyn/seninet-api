from fastapi import FastAPI


def register_routers(app: FastAPI):
    from app.routers import auth_router, user_router

    app.include_router(auth_router, prefix="/api")
    app.include_router(user_router, prefix="/api")
