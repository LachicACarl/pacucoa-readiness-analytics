from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.access import Permission, Role, RolePermission

INSTITUTION_ADMIN_ROLE = "Institution Administrator"

INSTITUTION_ADMIN_PERMISSIONS = {
    "institution.details.read": "View institution details and information",
    "institution.settings.manage": "Manage institution settings and details",
    "institution.colleges.read": "View colleges within the institution",
    "institution.colleges.manage": "Create and update institution colleges",
    "institution.programs.read": "View academic programs within the institution",
    "institution.programs.manage": "Create and update academic programs",
}


def provision_institution_admin_role(db: Session) -> Role:
    """Create or update the Institution Administrator role and permissions.

    This operation does not assign the role to any user.
    """
    committed = False

    try:
        role = db.scalar(
            select(Role).where(Role.name == INSTITUTION_ADMIN_ROLE)
        )

        if role is None:
            role = Role(
                name=INSTITUTION_ADMIN_ROLE,
                description="Administrator for an individual institution",
            )
            db.add(role)
            db.flush()

        for code, description in INSTITUTION_ADMIN_PERMISSIONS.items():
            permission = db.scalar(
                select(Permission).where(Permission.code == code)
            )

            if permission is None:
                permission = Permission(
                    code=code,
                    description=description,
                )
                db.add(permission)
                db.flush()

            existing_link = db.scalar(
                select(RolePermission.id).where(
                    RolePermission.role_id == role.id,
                    RolePermission.permission_id == permission.id,
                )
            )

            if existing_link is None:
                db.add(
                    RolePermission(
                        role_id=role.id,
                        permission_id=permission.id,
                    )
                )

        db.flush()
        db.commit()
        committed = True
        return role

    finally:
        if not committed:
            db.rollback()
