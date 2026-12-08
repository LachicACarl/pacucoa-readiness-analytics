from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.access import Permission, RolePermission, UserRole


def has_platform_permission(
    db: Session,
    user_id: UUID,
    permission_code: str,
) -> bool:
    """Check a user's global platform permission, independent of institution membership."""
    permission_id = db.scalar(
        select(Permission.id)
        .join(RolePermission, RolePermission.permission_id == Permission.id)
        .join(UserRole, UserRole.role_id == RolePermission.role_id)
        .where(
            UserRole.user_id == user_id,
            UserRole.is_active.is_(True),
            Permission.code == permission_code,
        )
    )
    return permission_id is not None
