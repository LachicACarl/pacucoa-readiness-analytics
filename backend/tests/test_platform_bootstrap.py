import pytest
from sqlalchemy import create_engine, event, func, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.models.access import Permission, Role, RolePermission, UserRole
from app.models.audit import AuditLog
from app.models.user import User
from app.services.platform_bootstrap import (
    PLATFORM_PERMISSIONS,
    PLATFORM_ROLE,
    bootstrap_platform_admin,
)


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


def test_bootstrap_creates_initial_platform_admin(db):
    user = bootstrap_platform_admin(
        db,
        "ADMIN@example.test",
        "Platform Admin",
        "Secure-Test-Password-123!",
    )

    assert user.email == "admin@example.test"
    assert user.full_name == "Platform Admin"
    assert user.is_active is True
    assert user.is_superuser is False

    role = db.scalar(select(Role).where(Role.name == PLATFORM_ROLE))
    assert role is not None

    assignment = db.scalar(
        select(UserRole).where(
            UserRole.user_id == user.id,
            UserRole.role_id == role.id,
        )
    )
    assert assignment is not None
    assert assignment.is_active is True

    assert db.scalar(
        select(func.count()).select_from(RolePermission).where(
            RolePermission.role_id == role.id
        )
    ) == len(PLATFORM_PERMISSIONS)


def test_bootstrap_rejects_second_platform_admin(db):
    bootstrap_platform_admin(
        db,
        "first@example.test",
        "First Admin",
        "Secure-Test-Password-123!",
    )

    with pytest.raises(ValueError, match="already been used"):
        bootstrap_platform_admin(
            db,
            "second@example.test",
            "Second Admin",
            "Secure-Test-Password-456!",
        )

    assert db.scalar(
        select(func.count()).select_from(User)
    ) == 1


def test_bootstrap_reuses_existing_permissions_and_links(db):
    role = Role(
        name=PLATFORM_ROLE,
        description="Existing platform role",
    )
    db.add(role)
    db.flush()

    existing_links = []

    for code, description in PLATFORM_PERMISSIONS.items():
        permission = Permission(
            code=code,
            description=description,
        )
        db.add(permission)
        db.flush()

        link = RolePermission(
            role_id=role.id,
            permission_id=permission.id,
        )
        db.add(link)
        db.flush()
        existing_links.append(link.id)

    db.commit()

    user = bootstrap_platform_admin(
        db,
        "reuse@example.test",
        "Reuse Admin",
        "Secure-Test-Password-123!",
    )

    assert user.id is not None

    assert db.scalar(
        select(func.count()).select_from(Permission)
    ) == len(PLATFORM_PERMISSIONS)

    assert db.scalar(
        select(func.count()).select_from(RolePermission)
    ) == len(PLATFORM_PERMISSIONS)

    current_links = db.scalars(
        select(RolePermission.id).where(
            RolePermission.role_id == role.id
        )
    ).all()

    assert set(current_links) == set(existing_links)


def test_bootstrap_creates_audit_log(db):
    user = bootstrap_platform_admin(
        db,
        "audit@example.test",
        "Audit Admin",
        "Secure-Test-Password-123!",
    )

    audit = db.scalar(
        select(AuditLog).where(
            AuditLog.action == "platform.admin.bootstrap",
            AuditLog.entity_id == str(user.id),
        )
    )

    assert audit is not None
    assert audit.user_id == user.id
    assert audit.entity_type == "user"


def test_bootstrap_rolls_back_when_database_flush_fails(db):
    def fail_before_flush(session, flush_context, instances):
        raise RuntimeError("Simulated database failure")

    event.listen(db, "before_flush", fail_before_flush)

    try:
        with pytest.raises(RuntimeError, match="Simulated database failure"):
            bootstrap_platform_admin(
                db,
                "rollback@example.test",
                "Rollback Admin",
                "Secure-Test-Password-123!",
            )
    finally:
        event.remove(db, "before_flush", fail_before_flush)

    assert db.scalar(
        select(func.count()).select_from(User)
    ) == 0

    assert db.scalar(
        select(func.count()).select_from(Role)
    ) == 0

    assert db.scalar(
        select(func.count()).select_from(Permission)
    ) == 0

    assert db.scalar(
        select(func.count()).select_from(AuditLog)
    ) == 0
