from collections.abc import Generator
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.dependencies import get_db
from app.core.security import hash_password
from app.db.base import Base
from app.main import app
from app.models.academic import Institution
from app.models.access import (
    InstitutionMembership,
    Permission,
    Role,
    RolePermission,
    UserRole,
)
from app.models.audit import AuditLog
from app.models.user import User


@pytest.fixture
def test_database() -> Generator[sessionmaker[Session], None, None]:
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    factory = sessionmaker(
        bind=engine, autoflush=False, expire_on_commit=False
    )
    yield factory
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def client(test_database: sessionmaker[Session]) -> Generator[TestClient, None, None]:
    def override_get_db() -> Generator[Session, None, None]:
        with test_database() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def make_user(factory: sessionmaker[Session], email: str) -> User:
    with factory() as db:
        user = User(
            email=email,
            password_hash=hash_password("TestPassword123!"),
            full_name="API Test User",
            is_active=True,
            is_superuser=False,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user


def auth(client: TestClient, email: str) -> dict[str, str]:
    response = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "TestPassword123!"},
    )
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def make_institution(
    factory: sessionmaker[Session], name: str, code: str
) -> Institution:
    with factory() as db:
        institution = Institution(name=name, code=code, country="PH")
        db.add(institution)
        db.commit()
        db.refresh(institution)
        return institution


def grant_platform(
    factory: sessionmaker[Session], user_id: UUID, code: str
) -> None:
    with factory() as db:
        role = Role(name=f"Platform {code}")
        permission = Permission(code=code)
        db.add_all([role, permission])
        db.flush()
        db.add_all([
            RolePermission(role_id=role.id, permission_id=permission.id),
            UserRole(user_id=user_id, role_id=role.id, is_active=True),
        ])
        db.commit()


def grant_institution(
    factory: sessionmaker[Session],
    user_id: UUID,
    institution_id: UUID,
    code: str,
) -> None:
    with factory() as db:
        role = Role(name=f"Institution {code}")
        permission = Permission(code=code)
        db.add_all([role, permission])
        db.flush()
        db.add_all([
            RolePermission(role_id=role.id, permission_id=permission.id),
            InstitutionMembership(
                user_id=user_id,
                institution_id=institution_id,
                role_id=role.id,
                is_active=True,
            ),
        ])
        db.commit()


def test_list_requires_authentication(client: TestClient) -> None:
    assert client.get("/api/v1/institutions").status_code == 401


def test_platform_admin_can_create_list_and_audit(
    client: TestClient, test_database: sessionmaker[Session]
) -> None:
    user = make_user(test_database, "platform@example.test")
    grant_platform(test_database, user.id, "platform.institutions.manage")
    headers = auth(client, user.email)

    created = client.post(
        "/api/v1/institutions",
        headers=headers,
        json={"name": "Example University", "code": "EU", "country": "ph"},
    )
    assert created.status_code == 201
    assert created.json()["code"] == "EU"
    assert created.json()["country"] == "PH"

    listed = client.get("/api/v1/institutions", headers=headers)
    assert listed.status_code == 200
    assert [item["code"] for item in listed.json()] == ["EU"]

    with test_database() as db:
        audit = db.scalar(select(AuditLog).where(
            AuditLog.action == "institution.created",
            AuditLog.entity_id == created.json()["id"],
        ))
        assert audit is not None
        assert audit.user_id == user.id


def test_user_without_platform_permission_cannot_create(
    client: TestClient, test_database: sessionmaker[Session]
) -> None:
    user = make_user(test_database, "regular@example.test")
    response = client.post(
        "/api/v1/institutions",
        headers=auth(client, user.email),
        json={"name": "Blocked University", "code": "BU", "country": "PH"},
    )
    assert response.status_code == 403


def test_member_only_lists_institutions_with_read_permission(
    client: TestClient, test_database: sessionmaker[Session]
) -> None:
    user = make_user(test_database, "member@example.test")
    allowed = make_institution(test_database, "Allowed University", "AU")
    make_institution(test_database, "Other University", "OU")
    grant_institution(
        test_database, user.id, allowed.id, "institution.details.read"
    )

    response = client.get(
        "/api/v1/institutions", headers=auth(client, user.email)
    )
    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [str(allowed.id)]


def test_member_cannot_view_another_institution(
    client: TestClient, test_database: sessionmaker[Session]
) -> None:
    user = make_user(test_database, "scoped@example.test")
    own = make_institution(test_database, "Own University", "OWN")
    other = make_institution(test_database, "Other University", "OTH")
    grant_institution(
        test_database, user.id, own.id, "institution.details.read"
    )

    response = client.get(
        f"/api/v1/institutions/{other.id}",
        headers=auth(client, user.email),
    )
    assert response.status_code == 403


def test_institution_manager_can_update_and_audit(
    client: TestClient, test_database: sessionmaker[Session]
) -> None:
    user = make_user(test_database, "manager@example.test")
    institution = make_institution(test_database, "Original University", "OR")
    grant_institution(
        test_database, user.id, institution.id,
        "institution.settings.manage",
    )

    response = client.patch(
        f"/api/v1/institutions/{institution.id}",
        headers=auth(client, user.email),
        json={"name": "Updated University"},
    )
    assert response.status_code == 200
    assert response.json()["name"] == "Updated University"

    with test_database() as db:
        audit = db.scalar(select(AuditLog).where(
            AuditLog.action == "institution.updated",
            AuditLog.entity_id == str(institution.id),
        ))
        assert audit is not None
        assert audit.user_id == user.id


def test_read_only_member_cannot_update(
    client: TestClient, test_database: sessionmaker[Session]
) -> None:
    user = make_user(test_database, "reader@example.test")
    institution = make_institution(test_database, "Read Only University", "RO")
    grant_institution(
        test_database, user.id, institution.id, "institution.details.read"
    )

    response = client.patch(
        f"/api/v1/institutions/{institution.id}",
        headers=auth(client, user.email),
        json={"name": "Unauthorized Change"},
    )
    assert response.status_code == 403


@pytest.mark.parametrize(
    "payload",
    [
        {"name": "Existing University", "code": "NEW", "country": "PH"},
        {"name": "New University", "code": "EX", "country": "PH"},
    ],
)
def test_duplicate_name_or_code_returns_conflict(
    client: TestClient,
    test_database: sessionmaker[Session],
    payload: dict[str, str],
) -> None:
    user = make_user(test_database, "duplicate@example.test")
    grant_platform(test_database, user.id, "platform.institutions.manage")
    make_institution(test_database, "Existing University", "EX")

    response = client.post(
        "/api/v1/institutions",
        headers=auth(client, user.email),
        json=payload,
    )
    assert response.status_code == 409
