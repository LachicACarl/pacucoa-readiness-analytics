from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.dependencies import bearer_scheme, get_current_user
from app.core.security import verify_password
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import LoginRequest, LoginResponse, MessageResponse, UserResponse
from app.services.auth import (
    DEFAULT_SESSION_LIFETIME,
    create_user_session,
    revoke_user_session,
)

router = APIRouter()


@router.post(
    "/auth/login",
    response_model=LoginResponse,
    tags=["authentication"],
)
def login(
    payload: LoginRequest,
    db: Session = Depends(get_db),
) -> LoginResponse:
    email = payload.email.strip().lower()

    user = db.scalar(
        select(User).where(func.lower(User.email) == email)
    )

    if (
        user is None
        or not user.is_active
        or not verify_password(payload.password, user.password_hash)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    issued_at = datetime.now(UTC)
    token = create_user_session(
        db,
        user,
        lifetime=DEFAULT_SESSION_LIFETIME,
        now=issued_at,
    )

    db.commit()

    return LoginResponse(
        access_token=token,
        token_type="bearer",
        expires_at=issued_at + DEFAULT_SESSION_LIFETIME,
        user=UserResponse.model_validate(user),
    )


@router.post(
    "/auth/logout",
    response_model=MessageResponse,
    tags=["authentication"],
)
def logout(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MessageResponse:
    # get_current_user has already validated this token and its owner.
    if credentials is None:
        raise HTTPException(status_code=401, detail="Authentication required")

    revoked = revoke_user_session(db, credentials.credentials)

    if not revoked:
        raise HTTPException(status_code=401, detail="Session is no longer valid")

    db.commit()

    return MessageResponse(message="Successfully logged out")


@router.get(
    "/auth/me",
    response_model=UserResponse,
    tags=["authentication"],
)
def get_me(
    current_user: User = Depends(get_current_user),
) -> UserResponse:
    return UserResponse.model_validate(current_user)


from app.api.institutions import router as institutions_router

router.include_router(institutions_router)

from app.api.academic import router as academic_router

router.include_router(academic_router)
