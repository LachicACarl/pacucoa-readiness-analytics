from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import generate_session_token, hash_session_token
from app.models.sessions import UserSession
from app.models.user import User

DEFAULT_SESSION_LIFETIME = timedelta(hours=12)


def create_user_session(
    db: Session,
    user: User,
    lifetime: timedelta = DEFAULT_SESSION_LIFETIME,
    now: datetime | None = None,
) -> str:
    """Create a session and return its raw token once."""
    issued_at = now or datetime.now(UTC)

    token = generate_session_token()

    session_record = UserSession(
        user_id=user.id,
        token_hash=hash_session_token(token),
        expires_at=issued_at + lifetime,
    )

    db.add(session_record)
    db.flush()

    return token


def get_user_for_session(
    db: Session,
    token: str,
    now: datetime | None = None,
) -> User | None:
    """Return the active user associated with a valid session token."""
    if not token:
        return None

    token_hash = hash_session_token(token)

    session_record = db.scalar(
        select(UserSession).where(UserSession.token_hash == token_hash)
    )

    if session_record is None or session_record.revoked_at is not None:
        return None

    current_time = now or datetime.now(UTC)
    expires_at = session_record.expires_at

    # MySQL may return naive datetimes for timezone-aware columns.
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=UTC)

    if expires_at <= current_time:
        return None

    user = db.get(User, session_record.user_id)

    if user is None or not user.is_active:
        return None

    return user


def revoke_user_session(
    db: Session,
    token: str,
    now: datetime | None = None,
) -> bool:
    """Revoke a session. Returns False when the token is unknown."""
    if not token:
        return False

    token_hash = hash_session_token(token)

    session_record = db.scalar(
        select(UserSession).where(UserSession.token_hash == token_hash)
    )

    if session_record is None or session_record.revoked_at is not None:
        return False

    session_record.revoked_at = now or datetime.now(UTC)
    db.flush()

    return True
