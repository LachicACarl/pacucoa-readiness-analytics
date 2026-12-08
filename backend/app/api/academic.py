import json
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.dependencies import (
    get_current_user,
    get_db,
    require_institution_permission,
)
from app.models.academic import AcademicProgram, College, Institution
from app.models.audit import AuditLog
from app.models.user import User
from app.schemas.academic import (
    CollegeCreate,
    CollegeResponse,
    CollegeUpdate,
    ProgramCreate,
    ProgramResponse,
    ProgramUpdate,
)

router = APIRouter(tags=["academic resources"])

COLLEGE_READ = "institution.colleges.read"
COLLEGE_MANAGE = "institution.colleges.manage"
PROGRAM_READ = "institution.programs.read"
PROGRAM_MANAGE = "institution.programs.manage"


def _require_institution(
    db: Session,
    institution_id: UUID,
) -> Institution:
    institution = db.get(Institution, institution_id)

    if institution is None:
        raise HTTPException(status_code=404, detail="Institution not found")

    return institution


def _get_college(
    db: Session,
    institution_id: UUID,
    college_id: UUID,
) -> College:
    college = db.scalar(
        select(College).where(
            College.id == college_id,
            College.institution_id == institution_id,
        )
    )

    if college is None:
        raise HTTPException(status_code=404, detail="College not found")

    return college


def _get_program(
    db: Session,
    institution_id: UUID,
    program_id: UUID,
) -> AcademicProgram:
    program = db.scalar(
        select(AcademicProgram)
        .join(College, College.id == AcademicProgram.college_id)
        .where(
            AcademicProgram.id == program_id,
            College.institution_id == institution_id,
        )
    )

    if program is None:
        raise HTTPException(status_code=404, detail="Program not found")

    return program


def _audit(
    db: Session,
    user: User,
    action: str,
    entity_type: str,
    entity_id: UUID,
    details: dict,
) -> None:
    db.add(
        AuditLog(
            user_id=user.id,
            action=action,
            entity_type=entity_type,
            entity_id=str(entity_id),
            details=json.dumps(details, default=str),
        )
    )


# --------------------------------------------------
# COLLEGES
# --------------------------------------------------

@router.get(
    "/institutions/{institution_id}/colleges",
    response_model=list[CollegeResponse],
)
def list_colleges(
    institution_id: UUID,
    current_user: User = Depends(get_current_user),
    membership=Depends(require_institution_permission(COLLEGE_READ)),
    db: Session = Depends(get_db),
) -> list[College]:
    _require_institution(db, institution_id)

    return list(
        db.scalars(
            select(College)
            .where(College.institution_id == institution_id)
            .order_by(College.name)
        ).all()
    )


@router.post(
    "/institutions/{institution_id}/colleges",
    response_model=CollegeResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_college(
    institution_id: UUID,
    payload: CollegeCreate,
    current_user: User = Depends(get_current_user),
    membership=Depends(require_institution_permission(COLLEGE_MANAGE)),
    db: Session = Depends(get_db),
) -> College:
    _require_institution(db, institution_id)

    college = College(
        institution_id=institution_id,
        name=payload.name.strip(),
        code=payload.code.strip().upper(),
    )

    if len(college.name) < 2 or len(college.code) < 2:
        raise HTTPException(status_code=422, detail="College name and code are required")

    try:
        db.add(college)
        db.flush()

        _audit(
            db, current_user, "college.created", "college", college.id,
            {"name": college.name, "code": college.code},
        )

        db.commit()
        db.refresh(college)
        return college

    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="A college with that name already exists in this institution",
        ) from exc


@router.patch(
    "/institutions/{institution_id}/colleges/{college_id}",
    response_model=CollegeResponse,
)
def update_college(
    institution_id: UUID,
    college_id: UUID,
    payload: CollegeUpdate,
    current_user: User = Depends(get_current_user),
    membership=Depends(require_institution_permission(COLLEGE_MANAGE)),
    db: Session = Depends(get_db),
) -> College:
    _require_institution(db, institution_id)
    college = _get_college(db, institution_id, college_id)

    changes = payload.model_dump(exclude_unset=True)

    if not changes:
        raise HTTPException(status_code=422, detail="No changes were provided")

    if any(value is None for value in changes.values()):
        raise HTTPException(status_code=422, detail="College fields cannot be null")

    normalized = {}
    for field, value in changes.items():
        normalized[field] = value.strip()
        if field == "code":
            normalized[field] = normalized[field].upper()

        if len(normalized[field]) < 2:
            raise HTTPException(status_code=422, detail=f"Invalid {field}")

    previous = {field: getattr(college, field) for field in normalized}

    try:
        for field, value in normalized.items():
            setattr(college, field, value)

        db.flush()

        _audit(
            db, current_user, "college.updated", "college", college.id,
            {"before": previous, "after": normalized},
        )

        db.commit()
        db.refresh(college)
        return college

    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="A college with that name already exists in this institution",
        ) from exc


# --------------------------------------------------
# ACADEMIC PROGRAMS
# --------------------------------------------------

@router.get(
    "/institutions/{institution_id}/programs",
    response_model=list[ProgramResponse],
)
def list_programs(
    institution_id: UUID,
    current_user: User = Depends(get_current_user),
    membership=Depends(require_institution_permission(PROGRAM_READ)),
    db: Session = Depends(get_db),
) -> list[AcademicProgram]:
    _require_institution(db, institution_id)

    return list(
        db.scalars(
            select(AcademicProgram)
            .join(College, College.id == AcademicProgram.college_id)
            .where(College.institution_id == institution_id)
            .order_by(AcademicProgram.name)
        ).all()
    )


@router.post(
    "/institutions/{institution_id}/programs",
    response_model=ProgramResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_program(
    institution_id: UUID,
    payload: ProgramCreate,
    current_user: User = Depends(get_current_user),
    membership=Depends(require_institution_permission(PROGRAM_MANAGE)),
    db: Session = Depends(get_db),
) -> AcademicProgram:
    _require_institution(db, institution_id)
    _get_college(db, institution_id, payload.college_id)

    program = AcademicProgram(
        college_id=payload.college_id,
        name=payload.name.strip(),
        code=payload.code.strip().upper(),
        degree_level=payload.degree_level.strip() if payload.degree_level else None,
        status=payload.status,
    )

    if len(program.name) < 2 or len(program.code) < 2:
        raise HTTPException(status_code=422, detail="Program name and code are required")

    try:
        db.add(program)
        db.flush()

        _audit(
            db, current_user, "program.created", "academic_program", program.id,
            {
                "college_id": str(program.college_id),
                "name": program.name,
                "code": program.code,
                "status": program.status,
            },
        )

        db.commit()
        db.refresh(program)
        return program

    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="A program with that code already exists in this college",
        ) from exc


@router.get(
    "/institutions/{institution_id}/programs/{program_id}",
    response_model=ProgramResponse,
)
def get_program(
    institution_id: UUID,
    program_id: UUID,
    current_user: User = Depends(get_current_user),
    membership=Depends(require_institution_permission(PROGRAM_READ)),
    db: Session = Depends(get_db),
) -> AcademicProgram:
    _require_institution(db, institution_id)
    return _get_program(db, institution_id, program_id)


@router.patch(
    "/institutions/{institution_id}/programs/{program_id}",
    response_model=ProgramResponse,
)
def update_program(
    institution_id: UUID,
    program_id: UUID,
    payload: ProgramUpdate,
    current_user: User = Depends(get_current_user),
    membership=Depends(require_institution_permission(PROGRAM_MANAGE)),
    db: Session = Depends(get_db),
) -> AcademicProgram:
    _require_institution(db, institution_id)
    program = _get_program(db, institution_id, program_id)

    changes = payload.model_dump(exclude_unset=True)

    if not changes:
        raise HTTPException(status_code=422, detail="No changes were provided")

    if any(value is None for field, value in changes.items() if field != "degree_level"):
        raise HTTPException(status_code=422, detail="Invalid program fields")

    if "college_id" in changes:
        _get_college(db, institution_id, changes["college_id"])

    normalized = {}
    for field, value in changes.items():
        if isinstance(value, str):
            value = value.strip()
            if field in {"name", "code"} and len(value) < 2:
                raise HTTPException(status_code=422, detail=f"Invalid {field}")
            if field == "code":
                value = value.upper()
        normalized[field] = value

    previous = {
        field: getattr(program, field)
        for field in normalized
    }

    try:
        for field, value in normalized.items():
            setattr(program, field, value)

        db.flush()

        _audit(
            db, current_user, "program.updated", "academic_program", program.id,
            {"before": previous, "after": normalized},
        )

        db.commit()
        db.refresh(program)
        return program

    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="A program with that code already exists in this college",
        ) from exc


@router.delete(
    "/institutions/{institution_id}/programs/{program_id}",
    response_model=ProgramResponse,
)
def archive_program(
    institution_id: UUID,
    program_id: UUID,
    current_user: User = Depends(get_current_user),
    membership=Depends(require_institution_permission(PROGRAM_MANAGE)),
    db: Session = Depends(get_db),
) -> AcademicProgram:
    _require_institution(db, institution_id)
    program = _get_program(db, institution_id, program_id)

    if program.status == "archived":
        raise HTTPException(status_code=409, detail="Program is already archived")

    previous_status = program.status
    program.status = "archived"

    _audit(
        db, current_user, "program.archived", "academic_program", program.id,
        {"previous_status": previous_status, "status": "archived"},
    )

    db.commit()
    db.refresh(program)
    return program
