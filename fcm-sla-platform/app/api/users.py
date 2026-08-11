from fastapi import APIRouter, Depends
from sqlalchemy import select

from app.core.dependencies import CurrentUser, DbSession, require_roles
from app.models.user import User
from app.schemas.user import UserResponse

router = APIRouter(prefix="/api/v1/users", tags=["Users"])


@router.get("/me", response_model=UserResponse)
def read_me(current_user: CurrentUser):
    return current_user


@router.get("/", response_model=list[UserResponse], dependencies=[Depends(require_roles("ADMIN", "COMPLIANCE_MANAGER", "AUDITOR"))])
def list_users(db: DbSession):
    return list(db.scalars(select(User).order_by(User.created_at.desc())))

