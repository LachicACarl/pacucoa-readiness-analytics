import pytest
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.models.access import Permission, Role, RolePermission, UserRole
from app.models.user import User
from app.services.institution_setup import (
    INSTITUTION_ADMIN_PERMISSIONS,
    INSTITUTION_ADMIN_ROLE,
    provision_institution_admin_role,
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


def test_provision_creates_role_and_permissions(db):
    role = provision_institution_admin_role(db)

    assert role.name == INSTITUTION_ADMIN_ROLE

    permissions = db.scalars(
        select(Permission)
        .join(RolePermission, RolePermission.permission_id == Permission.id)
        .where(RolePermission.role_id == role.id)
    ).all()

    assert {permission.code for permission in permissions} == set(
        INSTITUTION_ADMIN_PERMISSIONS
    )


def test_provision_is_idempotent(db):
    first_role = provision_institution_admin_role(db)
    first_role_id = first_role.id

    second_role = provision_institution_admin_role(db)

    assert second_role.id == first_role_id
    assert db.scalar(select(func.count()).select_from(Role)) == 1
    assert db.scalar(select(func.count()).select_from(Permission)) == 6
    assert db.scalar(select(func.count()).select_from(RolePermission)) == 6


def test_provision_does_not_assign_role_to_users(db):
    user = User(
        email="member@example.test",
        password_hash="test-hash",
        full_name="Test Member",
        is_active=True,
        is_superuser=False,
    )
    db.add(user)
    db.commit()

    role = provision_institution_admin_role(db)

    assignment_count = db.scalar(
        select(func.count()).select_from(UserRole).where(
            UserRole.role_id == role.id
        )
    )

    assert assignment_count == 0


def test_provision_reuses_existing_role_and_permission(db):
    role = Role(name=INSTITUTION_ADMIN_ROLE, description="Existing role")
    db.add(role)
    db.flush()

    existing_permission = Permission(
        code="institution.details.read",
        description="Existing permission",
    )
    db.add(existing_permission)
    db.flush()

    db.add(
        RolePermission(
            role_id=role.id,
            permission_id=existing_permission.id,
        )
    )
    db.commit()

    result = provision_institution_admin_role(db)

    assert result.id == role.id
    assert db.scalar(select(func.count()).select_from(Role)) == 1
    assert db.scalar(select(func.count()).select_from(Permission)) == 6
    assert db.scalar(select(func.count()).select_from(RolePermission)) == 6


def test_provision_rolls_back_on_failure(db):
    from sqlalchemy import event

    def fail_before_flush(session, flush_context, instances):
        raise RuntimeError("Simulated provisioning failure")

    event.listen(db, "before_flush", fail_before_flush)

    try:
        with pytest.raises(RuntimeError, match="Simulated provisioning failure"):
            provision_institution_admin_role(db)
    finally:
        event.remove(db, "before_flush", fail_before_flush)

    assert db.scalar(select(func.count()).select_from(Role)) == 0
    assert db.scalar(select(func.count()).select_from(Permission)) == 0
