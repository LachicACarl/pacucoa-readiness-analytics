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
from app.models.academic import AcademicProgram, College, Institution
from app.models.access import (
    InstitutionMembership,
    Permission,
    Role,
    RolePermission,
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
    factory = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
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
            full_name="Academic API Test User",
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
    factory: sessionmaker[Session],
    name: str,
    code: str,
) -> Institution:
    with factory() as db:
        institution = Institution(name=name, code=code, country="PH")
        db.add(institution)
        db.commit()
        db.refresh(institution)
        return institution


def make_college(
    factory: sessionmaker[Session],
    institution_id: UUID,
    name: str = "College of Information Technology",
    code: str = "CIT",
) -> College:
    with factory() as db:
        college = College(
            institution_id=institution_id,
            name=name,
            code=code,
        )
        db.add(college)
        db.commit()
        db.refresh(college)
        return college


def grant_institution(
    factory: sessionmaker[Session],
    user_id: UUID,
    institution_id: UUID,
    *codes: str,
) -> None:
    with factory() as db:
        role = Role(name=f"Academic Test Role {user_id}")
        db.add(role)
        db.flush()

        for code in codes:
            permission = db.scalar(
                select(Permission).where(Permission.code == code)
            )
            if permission is None:
                permission = Permission(code=code)
                db.add(permission)
                db.flush()

            db.add(
                RolePermission(
                    role_id=role.id,
                    permission_id=permission.id,
                )
            )

        db.add(
            InstitutionMembership(
                user_id=user_id,
                institution_id=institution_id,
                role_id=role.id,
                is_active=True,
            )
        )
        db.commit()


def test_college_endpoints_require_authentication(client: TestClient) -> None:
    response = client.get(
        "/api/v1/institutions/00000000-0000-0000-0000-000000000001/colleges"
    )
    assert response.status_code == 401


def test_college_manager_can_create_list_and_audit(
    client: TestClient,
    test_database: sessionmaker[Session],
) -> None:
    user = make_user(test_database, "college-manager@example.test")
    institution = make_institution(test_database, "College Test University", "CTU")
    grant_institution(
        test_database,
        user.id,
        institution.id,
        "institution.colleges.read",
        "institution.colleges.manage",
    )
    headers = auth(client, user.email)

    created = client.post(
        f"/api/v1/institutions/{institution.id}/colleges",
        headers=headers,
        json={"name": "College of Computing", "code": "cc"},
    )

    assert created.status_code == 201
    assert created.json()["name"] == "College of Computing"
    assert created.json()["code"] == "CC"
    assert created.json()["institution_id"] == str(institution.id)

    listed = client.get(
        f"/api/v1/institutions/{institution.id}/colleges",
        headers=headers,
    )
    assert listed.status_code == 200
    assert [item["id"] for item in listed.json()] == [created.json()["id"]]

    with test_database() as db:
        audit = db.scalar(
            select(AuditLog).where(
                AuditLog.action == "college.created",
                AuditLog.entity_id == created.json()["id"],
            )
        )
        assert audit is not None
        assert audit.user_id == user.id


def test_college_read_only_member_cannot_create(
    client: TestClient,
    test_database: sessionmaker[Session],
) -> None:
    user = make_user(test_database, "college-reader@example.test")
    institution = make_institution(test_database, "Reader University", "RU")
    grant_institution(
        test_database,
        user.id,
        institution.id,
        "institution.colleges.read",
    )

    response = client.post(
        f"/api/v1/institutions/{institution.id}/colleges",
        headers=auth(client, user.email),
        json={"name": "Unauthorized College", "code": "UC"},
    )
    assert response.status_code == 403


def test_college_listing_is_scoped_to_institution(
    client: TestClient,
    test_database: sessionmaker[Session],
) -> None:
    user = make_user(test_database, "college-scope@example.test")
    own = make_institution(test_database, "Own College University", "OCU")
    other = make_institution(test_database, "Other College University", "XCU")
    own_college = make_college(test_database, own.id, "Own College", "OWN")
    make_college(test_database, other.id, "Other College", "OTH")

    grant_institution(
        test_database,
        user.id,
        own.id,
        "institution.colleges.read",
    )

    response = client.get(
        f"/api/v1/institutions/{own.id}/colleges",
        headers=auth(client, user.email),
    )

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [str(own_college.id)]


def test_program_manager_can_create_update_and_archive(
    client: TestClient,
    test_database: sessionmaker[Session],
) -> None:
    user = make_user(test_database, "program-manager@example.test")
    institution = make_institution(test_database, "Program Test University", "PTU")
    college = make_college(test_database, institution.id)

    grant_institution(
        test_database,
        user.id,
        institution.id,
        "institution.programs.read",
        "institution.programs.manage",
    )
    headers = auth(client, user.email)

    created = client.post(
        f"/api/v1/institutions/{institution.id}/programs",
        headers=headers,
        json={
            "college_id": str(college.id),
            "name": "Bachelor of Science in Information Technology",
            "code": "BSIT",
            "degree_level": "Bachelor",
        },
    )

    assert created.status_code == 201
    program_id = created.json()["id"]
    assert created.json()["status"] == "active"

    updated = client.patch(
        f"/api/v1/institutions/{institution.id}/programs/{program_id}",
        headers=headers,
        json={"status": "for_review", "degree_level": None},
    )

    assert updated.status_code == 200
    assert updated.json()["status"] == "for_review"
    assert updated.json()["degree_level"] is None

    archived = client.delete(
        f"/api/v1/institutions/{institution.id}/programs/{program_id}",
        headers=headers,
    )

    assert archived.status_code == 200
    assert archived.json()["status"] == "archived"

    with test_database() as db:
        program = db.get(AcademicProgram, UUID(program_id))
        assert program is not None
        assert program.status == "archived"

        audit = db.scalar(
            select(AuditLog).where(
                AuditLog.action == "program.archived",
                AuditLog.entity_id == program_id,
            )
        )
        assert audit is not None
        assert audit.user_id == user.id


def test_program_creation_rejects_college_from_another_institution(
    client: TestClient,
    test_database: sessionmaker[Session],
) -> None:
    user = make_user(test_database, "program-scope@example.test")
    own = make_institution(test_database, "Own Program University", "OPU")
    other = make_institution(test_database, "Other Program University", "ZPU")
    foreign_college = make_college(test_database, other.id, "Foreign College", "FC")

    grant_institution(
        test_database,
        user.id,
        own.id,
        "institution.programs.manage",
    )

    response = client.post(
        f"/api/v1/institutions/{own.id}/programs",
        headers=auth(client, user.email),
        json={
            "college_id": str(foreign_college.id),
            "name": "Unauthorized Program",
            "code": "UP",
        },
    )

    assert response.status_code == 404


def test_program_from_another_institution_is_not_accessible(
    client: TestClient,
    test_database: sessionmaker[Session],
) -> None:
    user = make_user(test_database, "program-reader@example.test")
    own = make_institution(test_database, "Own Program Read University", "PRU")
    other = make_institution(test_database, "Other Program Read University", "QPU")
    foreign_college = make_college(test_database, other.id, "Foreign Program College", "FPC")

    with test_database() as db:
        program = AcademicProgram(
            college_id=foreign_college.id,
            name="Foreign Program",
            code="FP",
            degree_level="Bachelor",
            status="active",
        )
        db.add(program)
        db.commit()
        db.refresh(program)
        foreign_program_id = program.id

    grant_institution(
        test_database,
        user.id,
        own.id,
        "institution.programs.read",
    )

    response = client.get(
        f"/api/v1/institutions/{own.id}/programs/{foreign_program_id}",
        headers=auth(client, user.email),
    )

    assert response.status_code == 404


def test_program_read_only_member_cannot_create(
    client: TestClient,
    test_database: sessionmaker[Session],
) -> None:
    user = make_user(test_database, "program-readonly@example.test")
    institution = make_institution(test_database, "Read Only Program University", "ROU")
    college = make_college(test_database, institution.id)

    grant_institution(
        test_database,
        user.id,
        institution.id,
        "institution.programs.read",
    )

    response = client.post(
        f"/api/v1/institutions/{institution.id}/programs",
        headers=auth(client, user.email),
        json={
            "college_id": str(college.id),
            "name": "Blocked Program",
            "code": "BP",
        },
    )

    assert response.status_code == 403


def test_duplicate_program_code_returns_conflict(
    client: TestClient,
    test_database: sessionmaker[Session],
) -> None:
    user = make_user(test_database, "program-duplicate@example.test")
    institution = make_institution(test_database, "Duplicate Program University", "DPU")
    college = make_college(test_database, institution.id)

    with test_database() as db:
        db.add(
            AcademicProgram(
                college_id=college.id,
                name="Existing Program",
                code="DUP",
                degree_level="Bachelor",
                status="active",
            )
        )
        db.commit()

    grant_institution(
        test_database,
        user.id,
        institution.id,
        "institution.programs.manage",
    )

    response = client.post(
        f"/api/v1/institutions/{institution.id}/programs",
        headers=auth(client, user.email),
        json={
            "college_id": str(college.id),
            "name": "Duplicate Program",
            "code": "dup",
        },
    )

    assert response.status_code == 409


def test_invalid_program_status_is_rejected(
    client: TestClient,
    test_database: sessionmaker[Session],
) -> None:
    user = make_user(test_database, "program-status@example.test")
    institution = make_institution(test_database, "Status University", "STU")
    college = make_college(test_database, institution.id)

    grant_institution(
        test_database,
        user.id,
        institution.id,
        "institution.programs.manage",
    )

    response = client.post(
        f"/api/v1/institutions/{institution.id}/programs",
        headers=auth(client, user.email),
        json={
            "college_id": str(college.id),
            "name": "Invalid Status Program",
            "code": "ISP",
            "status": "pending",
        },
    )

    assert response.status_code == 422
