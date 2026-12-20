from datetime import datetime
from enum import IntEnum

from sqlalchemy import CheckConstraint, DateTime, String, UniqueConstraint, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class AccessLevel(IntEnum):
    PUBLIC = 0
    INTERNAL = 1
    CONFIDENTIAL = 2
    SECRET = 3

    @property
    def label(self) -> str:
        return self.name.lower()


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        UniqueConstraint("login", name="uq_users_login"),
        CheckConstraint("clearance BETWEEN 0 AND 3", name="ck_users_clearance"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    login: Mapped[str] = mapped_column(String(32))
    password_hash: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    clearance: Mapped[int] = mapped_column(default=AccessLevel.PUBLIC, server_default="0")


class Resource(Base):
    __tablename__ = "resources"
    __table_args__ = (CheckConstraint("classification BETWEEN 0 AND 3", name="ck_resources_classification"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(100))
    classification: Mapped[int]
    content: Mapped[str] = mapped_column(String(600))
