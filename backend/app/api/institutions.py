import json
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, get_db
from app.models.academic import Institution
from app.models.access import InstitutionMembership
from app.models.audit import AuditLog
from app.models.user import User
from app.schemas.institutions import (
    InstitutionCreate,
    InstitutionResponse,
    InstitutionUpdate,
)
from app.services.authorization import has_institution_permission
from app.services.platform_authorization import has_platform_permission

router = APIRouter(prefix="/institutions", tags=["institutions"])

PLATFORM_MANAGE = "platform.institutions.manage"
INSTITUTION_READ = "institution.details.read"
INSTITUTION_MANAGE = "institution.settings.manage"


def _can_read_institution(
    db: Session,
    user: User,
    institution_id: UUID,
) -> bool:
    return has_platform_permission(db, user.id, PLATFORM_MANAGE) or (
        has_institution_permission(db, user.id, institution_id, INSTITUTION_READ)
    )


def _can_manage_institution(
    db: Session,
    user: User,
    institution_id: UUID,
) -> bool:
    return has_platform_permission(db, user.id, PLATFORM_MANAGE) or (
        has_institution_permission(db, user.id, institution_id, INSTITUTION_MANAGE)
    )


@router.get("", response_model=list[InstitutionResponse])
def list_institutions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[Institution]:
    if has_platform_permission(db, current_user.id, PLATFORM_MANAGE):
        statement = select(Institution).order_by(Institution.name)
    else:
        statement = (
            select(Institution)
            .join(
                InstitutionMembership,
                InstitutionMembership.institution_id == Institution.id,
            )
            .where(
                InstitutionMembership.user_id == current_user.id,
                InstitutionMembership.is_active.is_(True),
            )
            .order_by(Institution.name)
        )

    institutions = list(db.scalars(statement).unique().all())

    if not has_platform_permission(db, current_user.id, PLATFORM_MANAGE):
        institutions = [
            institution
            for institution in institutions
            if has_institution_permission(
                db,
                current_user.id,
                institution.id,
                INSTITUTION_READ,
            )
        ]

    return institutions


@router.get("/{institution_id}", response_model=InstitutionResponse)
def get_institution(
    institution_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Institution:
    institution = db.get(Institution, institution_id)

    if institution is None:
        raise HTTPException(status_code=404, detail="Institution not found")

    if not _can_read_institution(db, current_user, institution_id):
        raise HTTPException(
            status_code=403,
            detail="You do not have permission to view this institution",
        )

    return institution


@router.post(
    "",
    response_model=InstitutionResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_institution(
    payload: InstitutionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Institution:
    if not has_platform_permission(db, current_user.id, PLATFORM_MANAGE):
        raise HTTPException(
            status_code=403,
            detail="Platform institution-management permission required",
        )

    institution = Institution(
        name=payload.name.strip(),
        code=payload.code.strip().upper(),
        country=payload.country.strip().upper(),
    )

    if len(institution.name) < 2 or len(institution.code) < 2:
        raise HTTPException(status_code=422, detail="Name and code must not be blank")

    try:
        db.add(institution)
        db.flush()

        db.add(
            AuditLog(
                user_id=current_user.id,
                action="institution.created",
                entity_type="institution",
                entity_id=str(institution.id),
                details=json.dumps(
                    {
                        "name": institution.name,
                        "code": institution.code,
                        "country": institution.country,
                    }
                ),
            )
        )
        db.commit()
        db.refresh(institution)
        return institution
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="An institution with that name or code already exists",
        ) from exc


@router.patch("/{institution_id}", response_model=InstitutionResponse)
def update_institution(
    institution_id: UUID,
    payload: InstitutionUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Institution:
    institution = db.get(Institution, institution_id)

    if institution is None:
        raise HTTPException(status_code=404, detail="Institution not found")

    if not _can_manage_institution(db, current_user, institution_id):
        raise HTTPException(
            status_code=403,
            detail="You do not have permission to manage this institution",
        )

    changes = payload.model_dump(exclude_unset=True)

    if not changes:
        raise HTTPException(status_code=422, detail="No changes were provided")

    if any(value is None for value in changes.values()):
        raise HTTPException(status_code=422, detail="Institution fields cannot be null")

    normalized = {}
    for field, value in changes.items():
        normalized[field] = value.strip()
        if field in {"code", "country"}:
            normalized[field] = normalized[field].upper()

    if "name" in normalized and len(normalized["name"]) < 2:
        raise HTTPException(status_code=422, detail="Institution name is too short")

    if "code" in normalized and len(normalized["code"]) < 2:
        raise HTTPException(status_code=422, detail="Institution code is too short")

    previous = {
        field: getattr(institution, field)
        for field in normalized
    }

    try:
        for field, value in normalized.items():
            setattr(institution, field, value)

        db.flush()

        db.add(
            AuditLog(
                user_id=current_user.id,
                action="institution.updated",
                entity_type="institution",
                entity_id=str(institution.id),
                details=json.dumps(
                    {
                        "before": previous,
                        "after": normalized,
                    }
                ),
            )
        )
        db.commit()
        db.refresh(institution)
        return institution
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="An institution with that name or code already exists",
        ) from exc
