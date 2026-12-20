from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from itsdangerous import BadSignature
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from .config import settings
from .db import get_db
from .models import AccessLevel, Resource, User
from .security import TOKEN_TTL, hasher, logger, tokens, verify_password


app = FastAPI(title="Steam Library · API мандатного доступа")
bearer = HTTPBearer(auto_error=False)
Db = Annotated[Session, Depends(get_db)]


class Credentials(BaseModel):
    login: str = Field(pattern=r"^[a-zA-Z0-9._-]{3,32}$")
    password: str = Field(min_length=1, max_length=1024)


def password_is_valid(password: str) -> bool:
    return (
        len(password) >= 8
        and any(character.isupper() for character in password)
        and any(character.islower() for character in password)
        and any(character.isdigit() for character in password)
        and any(not character.isalnum() and not character.isspace() for character in password)
    )


def current_user(
    db: Db, auth: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]
) -> User:
    if auth is not None:
        try:
            user_id = tokens.loads(auth.credentials, max_age=TOKEN_TTL)
        except BadSignature:
            pass
        else:
            user = db.get(User, user_id)
            if user is not None:
                return user
    raise HTTPException(401, "Войдите в систему", headers={"WWW-Authenticate": "Bearer"})


CurrentUser = Annotated[User, Depends(current_user)]


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, error: RequestValidationError):
    logger.info("validation_failed")
    messages = {
        "login": "Логин должен содержать 3–32 символа: латинские буквы, цифры, точку, дефис или подчёркивание.",
        "password": "Введите пароль длиной до 1024 символов.",
    }
    details = [
        {"field": str(item["loc"][-1]), "message": messages.get(item["loc"][-1], "Проверьте данные запроса.")}
        for item in error.errors()
    ]
    return JSONResponse(status_code=422, content={"detail": details})


@app.exception_handler(SQLAlchemyError)
async def database_error(request: Request, error: SQLAlchemyError):
    logger.error("database_error")
    return JSONResponse(status_code=500, content={"detail": "Ошибка базы данных. Попробуйте позже."})


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/register", status_code=201)
def register(credentials: Credentials, db: Db):
    if not password_is_valid(credentials.password):
        logger.info("validation_failed")
        raise HTTPException(422, "Пароль должен содержать минимум 8 символов, заглавную и строчную буквы, цифру и спецсимвол.")
    db.add(User(login=credentials.login, password_hash=hasher.hash(credentials.password)))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        if db.scalar(select(User.id).where(User.login == credentials.login)) is None:
            raise
        logger.info("registration_duplicate")
        raise HTTPException(409, "Этот логин уже занят") from None
    logger.info("registration_succeeded")
    return {"message": "Пользователь создан", "clearance": AccessLevel.PUBLIC.label}


@app.post("/api/login")
def login(credentials: Credentials, db: Db):
    user = db.scalar(select(User).where(User.login == credentials.login))
    if user is None or not verify_password(user.password_hash, credentials.password):
        raise HTTPException(401, "Неверный логин или пароль")
    return {
        "token": tokens.dumps(user.id),
        "login": user.login,
        "clearance": AccessLevel(user.clearance).label,
    }


@app.get("/api/demo")
def demo():
    return {"enabled": settings.demo_enabled}


def resource_summary(resource: Resource, user: User):
    return {
        "id": resource.id,
        "title": resource.title,
        "classification": AccessLevel(resource.classification).label,
        "allowed": user.clearance >= resource.classification,
    }


@app.get("/api/resources")
def list_resources(user: CurrentUser, db: Db):
    resources = db.scalars(select(Resource).order_by(Resource.classification, Resource.id))
    return [resource_summary(resource, user) for resource in resources]


@app.get("/api/resources/{resource_id}")
def read_resource(resource_id: int, user: CurrentUser, db: Db):
    resource = db.get(Resource, resource_id)
    if resource is None:
        raise HTTPException(404, "Материал не найден")
    summary = resource_summary(resource, user)
    if not summary["allowed"]:
        raise HTTPException(403, "Ваш уровень допуска ниже уровня секретности материала")
    return {**summary, "content": resource.content}
