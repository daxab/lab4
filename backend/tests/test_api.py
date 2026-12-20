from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import engine, get_db
from app.main import app
from app.models import AccessLevel, Resource, User
from app.security import hasher


@pytest.fixture
def client():
    with engine.connect() as connection:
        transaction = connection.begin()

        def test_db():
            with Session(bind=connection, join_transaction_mode="create_savepoint") as session:
                yield session

        app.dependency_overrides[get_db] = test_db
        try:
            with TestClient(app) as test_client:
                yield test_client, connection
        finally:
            app.dependency_overrides.pop(get_db)
            transaction.rollback()


def credentials():
    return {"login": "test." + uuid4().hex[:12], "password": "ProbePass!42"}


@pytest.mark.parametrize("password", ["ProbePass!42", "Пароль!42"])
def test_registration_persists_argon2id_hash(client, password):
    http, connection = client
    data = credentials()
    data["password"] = password
    response = http.post("/api/register", json=data)
    assert response.status_code == 201
    assert response.json()["clearance"] == "public"
    with Session(bind=connection) as db:
        user = db.scalar(select(User).where(User.login == data["login"]))
        assert user.created_at is not None
        assert user.clearance == AccessLevel.PUBLIC
        assert user.password_hash.startswith("$argon2id$")
        assert hasher.verify(user.password_hash, data["password"])


def test_duplicate_login_returns_conflict(client):
    http, _ = client
    data = credentials()
    assert http.post("/api/register", json=data).status_code == 201
    assert http.post("/api/register", json=data).status_code == 409


def test_weak_password_returns_unprocessable_entity(client):
    http, _ = client
    data = {**credentials(), "password": "weak-private-value"}
    response = http.post("/api/register", json=data)
    assert response.status_code == 422
    assert data["password"] not in response.text


def authorize(http, data):
    response = http.post("/api/login", json=data)
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['token']}"}


def resource_id(connection, level):
    return connection.scalar(select(Resource.id).where(Resource.classification == level))


def test_equal_clearance_allows_read(client):
    http, connection = client
    data = credentials()
    assert http.post("/api/register", json=data).status_code == 201
    response = http.get(f"/api/resources/{resource_id(connection, AccessLevel.PUBLIC)}", headers=authorize(http, data))
    assert response.status_code == 200
    assert response.json()["content"]


def test_lower_clearance_cannot_read_secret(client):
    http, connection = client
    data = credentials()
    assert http.post("/api/register", json=data).status_code == 201
    headers = authorize(http, data)
    secret_id = resource_id(connection, AccessLevel.SECRET)
    entries = http.get("/api/resources", headers=headers).json()
    secret = next(entry for entry in entries if entry["id"] == secret_id)
    assert secret["allowed"] is False
    assert "content" not in secret
    response = http.get(f"/api/resources/{secret_id}", headers=headers)
    assert response.status_code == 403
    assert "content" not in response.json()
