from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.access import InstitutionMembership, Permission, RolePermission


def get_active_membership(
    db: Session,
    user_id: UUID,
    institution_id: UUID,
) -> InstitutionMembership | None:
    """Return an active membership for a user and institution."""
    return db.scalar(
        select(InstitutionMembership).where(
            InstitutionMembership.user_id == user_id,
            InstitutionMembership.institution_id == institution_id,
            InstitutionMembership.is_active.is_(True),
        )
    )


def role_has_permission(
    db: Session,
    role_id: UUID,
    permission_code: str,
) -> bool:
    """Check whether a role has a specific permission."""
    permission_id = db.scalar(
        select(Permission.id)
        .join(
            RolePermission,
            RolePermission.permission_id == Permission.id,
        )
        .where(
            RolePermission.role_id == role_id,
            Permission.code == permission_code,
        )
    )

    return permission_id is not None


def has_institution_permission(
    db: Session,
    user_id: UUID,
    institution_id: UUID,
    permission_code: str,
) -> bool:
    """Check permission through the user's active institution membership."""
    membership = get_active_membership(db, user_id, institution_id)

    if membership is None:
        return False

    return role_has_permission(db, membership.role_id, permission_code)
