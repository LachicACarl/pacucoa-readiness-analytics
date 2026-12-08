from app.db.base import Base


def test_role_permissions_registered_in_metadata() -> None:
    assert "role_permissions" in Base.metadata.tables


def test_existing_rbac_tables_registered_in_metadata() -> None:
    expected = {
        "users",
        "roles",
        "permissions",
        "user_roles",
        "role_permissions",
        "institutions",
    }

    assert expected.issubset(Base.metadata.tables.keys())

def test_phase_two_models_registered_in_metadata():
    from app.db.base import Base

    assert "user_sessions" in Base.metadata.tables
    assert "institution_memberships" in Base.metadata.tables


def test_institution_membership_has_unique_user_institution_constraint():
    from app.db.base import Base

    table = Base.metadata.tables["institution_memberships"]
    constraints = {
        constraint.name
        for constraint in table.constraints
    }

    assert "uq_memberships_user_institution" in constraints


def test_user_session_token_hash_is_unique():
    from app.db.base import Base

    table = Base.metadata.tables["user_sessions"]
    token_hash = table.columns["token_hash"]

    assert token_hash.unique is True
    assert token_hash.nullable is False
    assert token_hash.type.length == 64
