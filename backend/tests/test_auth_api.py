from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.dependencies import get_db
from app.core.security import hash_password
from app.db.base import Base
from app.main import app
from app.models.user import User


@pytest.fixture
def test_database() -> Generator[sessionmaker[Session], None, None]:
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)

    testing_session = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False,
    )

    yield testing_session

    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def client(
    test_database: sessionmaker[Session],
) -> Generator[TestClient, None, None]:
    def override_get_db() -> Generator[Session, None, None]:
        with test_database() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def active_user(test_database: sessionmaker[Session]) -> User:
    with test_database() as db:
        user = User(
            email="active@example.test",
            password_hash=hash_password("TestPassword123!"),
            full_name="Active Test User",
            is_active=True,
            is_superuser=False,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user


def test_login_with_valid_credentials(
    client: TestClient,
    active_user: User,
) -> None:
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": active_user.email,
            "password": "TestPassword123!",
        },
    )

    assert response.status_code == 200

    data = response.json()
    assert data["access_token"]
    assert data["token_type"] == "bearer"
    assert data["user"]["email"] == active_user.email
    assert "password_hash" not in data["user"]


@pytest.mark.parametrize(
    ("email", "password"),
    [
        ("active@example.test", "WrongPassword123!"),
        ("unknown@example.test", "TestPassword123!"),
    ],
)
def test_login_rejects_invalid_credentials(
    client: TestClient,
    active_user: User,
    email: str,
    password: str,
) -> None:
    response = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_login_rejects_inactive_user(
    client: TestClient,
    test_database: sessionmaker[Session],
) -> None:
    with test_database() as db:
        db.add(
            User(
                email="inactive@example.test",
                password_hash=hash_password("TestPassword123!"),
                full_name="Inactive Test User",
                is_active=False,
                is_superuser=False,
            )
        )
        db.commit()

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "inactive@example.test",
            "password": "TestPassword123!",
        },
    )

    assert response.status_code == 401


def test_get_me_with_valid_token(
    client: TestClient,
    active_user: User,
) -> None:
    login = client.post(
        "/api/v1/auth/login",
        json={
            "email": active_user.email,
            "password": "TestPassword123!",
        },
    )
    token = login.json()["access_token"]

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["email"] == active_user.email
    assert data["full_name"] == active_user.full_name
    assert "password_hash" not in data
    assert "password" not in data


@pytest.mark.parametrize(
    "authorization",
    [
        None,
        "Bearer invalid-session-token",
    ],
)
def test_get_me_rejects_missing_or_invalid_token(
    client: TestClient,
    authorization: str | None,
) -> None:
    headers = {}
    if authorization is not None:
        headers["Authorization"] = authorization

    response = client.get("/api/v1/auth/me", headers=headers)

    assert response.status_code == 401


def test_logout_revokes_session_and_prevents_token_reuse(
    client: TestClient,
    active_user: User,
) -> None:
    login = client.post(
        "/api/v1/auth/login",
        json={
            "email": active_user.email,
            "password": "TestPassword123!",
        },
    )
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    logout = client.post(
        "/api/v1/auth/logout",
        headers=headers,
    )

    assert logout.status_code == 200
    assert logout.json()["message"] == "Successfully logged out"

    me = client.get(
        "/api/v1/auth/me",
        headers=headers,
    )

    assert me.status_code == 401
