
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.models.academic import Institution
from app.models.access import (
    InstitutionMembership,
    Permission,
    Role,
    RolePermission,
    UserRole,
)
from app.models.user import User
from app.services.authorization import (
    get_active_membership,
    has_institution_permission,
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


@pytest.fixture
def authorization_data(db: Session):
    user = User(
        email="rbac@example.test",
        password_hash="test-password-hash",
        full_name="RBAC Test User",
        is_active=True,
        is_superuser=False,
    )

    institution_a = Institution(
        name="Institution A",
        code="INST-A",
        country="PH",
    )
    institution_b = Institution(
        name="Institution B",
        code="INST-B",
        country="PH",
    )

    role = Role(name="Institution Evaluator")
    permission = Permission(
        code="institution.records.read",
        description="Read institution records",
    )

    db.add_all([
        user,
        institution_a,
        institution_b,
        role,
        permission,
    ])
    db.flush()

    membership = InstitutionMembership(
        user_id=user.id,
        institution_id=institution_a.id,
        role_id=role.id,
        is_active=True,
    )

    db.add(membership)
    db.add(
        RolePermission(
            role_id=role.id,
            permission_id=permission.id,
        )
    )
    db.commit()

    return {
        "user": user,
        "institution_a": institution_a,
        "institution_b": institution_b,
        "role": role,
        "permission": permission,
        "membership": membership,
    }


def test_active_membership_is_found(db, authorization_data):
    data = authorization_data

    membership = get_active_membership(
        db,
        data["user"].id,
        data["institution_a"].id,
    )

    assert membership is not None
    assert membership.is_active is True


def test_user_with_assigned_permission_is_authorized(
    db,
    authorization_data,
):
    data = authorization_data

    assert has_institution_permission(
        db,
        data["user"].id,
        data["institution_a"].id,
        "institution.records.read",
    )


def test_user_cannot_access_another_institution(
    db,
    authorization_data,
):
    data = authorization_data

    assert not has_institution_permission(
        db,
        data["user"].id,
        data["institution_b"].id,
        "institution.records.read",
    )


def test_inactive_membership_is_denied(
    db,
    authorization_data,
):
    data = authorization_data
    data["membership"].is_active = False
    db.flush()

    assert get_active_membership(
        db,
        data["user"].id,
        data["institution_a"].id,
    ) is None

    assert not has_institution_permission(
        db,
        data["user"].id,
        data["institution_a"].id,
        "institution.records.read",
    )


def test_missing_permission_is_denied(
    db,
    authorization_data,
):
    data = authorization_data

    assert not has_institution_permission(
        db,
        data["user"].id,
        data["institution_a"].id,
        "institution.records.delete",
    )


def test_global_role_does_not_grant_institution_access(
    db,
    authorization_data,
):
    data = authorization_data

    global_role = Role(name="Global Administrator")
    db.add(global_role)
    db.flush()

    db.add(
        UserRole(
            user_id=data["user"].id,
            role_id=global_role.id,
            is_active=True,
        )
    )
    db.flush()

    # The user has a global role but no membership in Institution B.
    assert not has_institution_permission(
        db,
        data["user"].id,
        data["institution_b"].id,
        "institution.records.read",
    )
