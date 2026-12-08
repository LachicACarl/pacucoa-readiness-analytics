from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.access import Permission, Role, RolePermission, UserRole
from app.models.audit import AuditLog
from app.models.user import User

PLATFORM_ROLE = "Platform Administrator"

PLATFORM_PERMISSIONS = {
    "platform.institutions.manage": "Create and manage institutions globally",
    "platform.access.manage": "Manage global platform access and permissions",
}


def bootstrap_platform_admin(
    db: Session,
    email: str,
    full_name: str,
    password: str,
) -> User:
    """Create the initial global platform administrator."""

    email = email.strip().lower()
    full_name = full_name.strip()

    if not email or "@" not in email or len(email) > 254:
        raise ValueError("Invalid email address.")

    if not full_name or len(full_name) > 160:
        raise ValueError("Invalid full name.")

    if len(password) < 12:
        raise ValueError("Password must contain at least 12 characters.")

    committed = False

    try:
        existing_user = db.scalar(
            select(User).where(User.email == email)
        )
        if existing_user is not None:
            raise ValueError("An account with that email already exists.")

        role = db.scalar(
            select(Role).where(Role.name == PLATFORM_ROLE)
        )

        if role is None:
            role = Role(
                name=PLATFORM_ROLE,
                description="Global platform administration role",
            )
            db.add(role)
            db.flush()

        existing_assignment = db.scalar(
            select(UserRole.id).where(UserRole.role_id == role.id)
        )
        if existing_assignment is not None:
            raise ValueError(
                "Platform administrator bootstrap has already been used."
            )

        user = User(
            email=email,
            full_name=full_name,
            password_hash=hash_password(password),
            is_active=True,
            is_superuser=False,
        )
        db.add(user)
        db.flush()

        for code, description in PLATFORM_PERMISSIONS.items():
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

        db.add(
            UserRole(
                user_id=user.id,
                role_id=role.id,
                is_active=True,
            )
        )

        db.add(
            AuditLog(
                user_id=user.id,
                action="platform.admin.bootstrap",
                entity_type="user",
                entity_id=str(user.id),
                details="Initial platform administrator provisioned",
            )
        )

        db.commit()
        committed = True
        return user


    finally:
        if not committed:
            db.rollback()
