import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.models.access import Permission, Role, RolePermission, UserRole
from app.models.user import User
from app.services.platform_authorization import has_platform_permission


@pytest.fixture
def db():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        yield session

    engine.dispose()


@pytest.fixture
def platform_data(db):
    user = User(
        email="platform@example.test",
        password_hash="test-password-hash",
        full_name="Platform Test User",
        is_active=True,
        is_superuser=False,
    )
    role = Role(name="Platform Test Administrator")
    permission = Permission(
        code="platform.institutions.manage",
        description="Manage institutions globally",
    )

    db.add_all([user, role, permission])
    db.flush()

    assignment = UserRole(
        user_id=user.id,
        role_id=role.id,
        is_active=True,
    )
    db.add(assignment)
    db.add(
        RolePermission(
            role_id=role.id,
            permission_id=permission.id,
        )
    )
    db.commit()

    return {
        "user": user,
        "role": role,
        "permission": permission,
        "assignment": assignment,
    }


def test_platform_permission_is_granted(db, platform_data):
    data = platform_data

    assert has_platform_permission(
        db,
        data["user"].id,
        "platform.institutions.manage",
    )


def test_missing_platform_permission_is_denied(db, platform_data):
    data = platform_data

    assert not has_platform_permission(
        db,
        data["user"].id,
        "platform.access.manage",
    )


def test_inactive_platform_assignment_is_denied(db, platform_data):
    data = platform_data
    data["assignment"].is_active = False
    db.flush()

    assert not has_platform_permission(
        db,
        data["user"].id,
        "platform.institutions.manage",
    )


def test_global_permission_does_not_require_institution_membership(
    db,
    platform_data,
):
    data = platform_data

    assert has_platform_permission(
        db,
        data["user"].id,
        "platform.institutions.manage",
    )

    # No InstitutionMembership is created in this test.
