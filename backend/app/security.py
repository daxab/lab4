import json
import logging
from datetime import datetime, timezone

from argon2 import PasswordHasher, Type
from argon2.exceptions import VerifyMismatchError
from itsdangerous import URLSafeTimedSerializer

from .config import settings


if settings.hash_scheme.lower() != "argon2id":
    raise ValueError("HASH_SCHEME must be argon2id")

hasher = PasswordHasher(
    time_cost=settings.argon2_time_cost,
    memory_cost=settings.argon2_memory_cost,
    parallelism=settings.argon2_parallelism,
    type=Type.ID,
)
tokens = URLSafeTimedSerializer(settings.secret_key, salt="register-lab.session")
TOKEN_TTL = 3600


def verify_password(password_hash: str, password: str) -> bool:
    try:
        return hasher.verify(password_hash, password)
    except VerifyMismatchError:
        return False


class JsonFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps({
            "time": datetime.fromtimestamp(record.created, timezone.utc).isoformat(),
            "level": record.levelname,
            "event": record.getMessage(),
        })


logger = logging.getLogger("lab")
logger.setLevel(logging.INFO)
logger.propagate = False
handler = logging.StreamHandler()
handler.setFormatter(JsonFormatter())
logger.addHandler(handler)
