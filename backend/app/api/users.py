from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import require_admin
from app.schemas.user import UserResponse, UserUpdate
from app.services.user_service import UserService

router = APIRouter(prefix="/api/users", tags=["用户管理"])


@router.get("", summary="用户列表(管理员)")
def list_users(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    team: str = Query(None),
    keyword: str = Query(None),
    db: Session = Depends(get_db),
    admin=Depends(require_admin),
):
    total, items = UserService.get_users(db, page, size, team, keyword)
    return {
        "total": total,
        "items": [UserResponse.model_validate(u) for u in items],
    }


@router.put("/{user_id}", response_model=UserResponse, summary="更新用户信息")
def update_user(user_id: int, data: UserUpdate, db: Session = Depends(get_db),
                admin=Depends(require_admin)):
    user = UserService.update_user(db, user_id, data, admin.id)
    return UserResponse.model_validate(user)


@router.put("/{user_id}/status", response_model=UserResponse, summary="启用/禁用用户")
def toggle_user_status(user_id: int, db: Session = Depends(get_db),
                       admin=Depends(require_admin)):
    user = UserService.toggle_status(db, user_id, admin.id)
    return UserResponse.model_validate(user)
