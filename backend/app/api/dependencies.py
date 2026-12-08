from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.access import InstitutionMembership
from app.models.user import User
from app.services.auth import get_user_for_session
from app.services.authorization import (
    get_active_membership,
    role_has_permission,
)
from app.services.platform_authorization import has_platform_permission

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = get_user_for_session(db, credentials.credentials)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired session",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


def require_institution_permission(permission_code: str):
    """Require an active institution membership with the specified permission."""
    if not permission_code.strip():
        raise ValueError("permission_code must not be empty")

    def dependency(
        institution_id: UUID,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db),
    ) -> InstitutionMembership:
        membership = get_active_membership(
            db,
            current_user.id,
            institution_id,
        )

        if membership is None or not role_has_permission(
            db,
            membership.role_id,
            permission_code,
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to access this institution resource",
            )

        return membership

    return dependency


def require_platform_permission(permission_code: str):
    """Require an explicit global platform permission."""
    if not permission_code.strip():
        raise ValueError("permission_code must not be empty")

    def dependency(
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db),
    ) -> User:
        if not has_platform_permission(db, current_user.id, permission_code):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this platform operation",
            )
        return current_user

    return dependency
