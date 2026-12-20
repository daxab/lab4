from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from .config import settings
from .db import engine
from .models import AccessLevel, User
from .security import hasher


def seed_demo_users():
    if not settings.demo_enabled:
        return
    users = [
        {"login": f"demo.{level.label}", "password_hash": hasher.hash(settings.demo_password), "clearance": level}
        for level in AccessLevel
    ]
    statement = insert(User).values(users).on_conflict_do_nothing(index_elements=["login"])
    with Session(engine) as db:
        db.execute(statement)
        db.commit()


if __name__ == "__main__":
    seed_demo_users()
