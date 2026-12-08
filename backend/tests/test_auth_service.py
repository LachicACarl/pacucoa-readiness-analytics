from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.core.security import hash_session_token
from app.db.base import Base
from app.models.sessions import UserSession
from app.models.user import User
from app.services.auth import (
    create_user_session,
    get_user_for_session,
    revoke_user_session,
)


@pytest.fixture
def db():
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        yield session

    engine.dispose()


@pytest.fixture
def active_user(db: Session) -> User:
    user = User(
        email="active@example.test",
        password_hash="test-password-hash",
        full_name="Active Test User",
        is_active=True,
    )
    db.add(user)
    db.flush()
    return user


def test_create_session_stores_only_token_hash(
    db: Session, active_user: User
) -> None:
    token = create_user_session(db, active_user)
    record = db.scalar(select(UserSession))

    assert record is not None
    assert record.token_hash == hash_session_token(token)
    assert record.token_hash != token
    assert len(record.token_hash) == 64


def test_valid_session_returns_active_user(
    db: Session, active_user: User
) -> None:
    token = create_user_session(db, active_user)

    result = get_user_for_session(db, token)

    assert result is not None
    assert result.id == active_user.id


def test_expired_session_is_rejected(
    db: Session, active_user: User
) -> None:
    issued_at = datetime(2026, 1, 1, tzinfo=UTC)
    token = create_user_session(
        db,
        active_user,
        lifetime=timedelta(hours=1),
        now=issued_at,
    )

    result = get_user_for_session(
        db,
        token,
        now=issued_at + timedelta(hours=1),
    )

    assert result is None


def test_revoked_session_is_rejected(
    db: Session, active_user: User
) -> None:
    token = create_user_session(db, active_user)

    assert revoke_user_session(db, token)
    assert get_user_for_session(db, token) is None


def test_inactive_user_session_is_rejected(
    db: Session, active_user: User
) -> None:
    token = create_user_session(db, active_user)
    active_user.is_active = False
    db.flush()

    assert get_user_for_session(db, token) is None


def test_unknown_session_token_is_rejected(db: Session) -> None:
    assert get_user_for_session(db, "unknown-token") is None


def test_revoking_unknown_token_returns_false(db: Session) -> None:
    assert revoke_user_session(db, "unknown-token") is False
