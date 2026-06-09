from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user
from app.services.dashboard_service import DashboardService

router = APIRouter(prefix="/api/dashboard", tags=["仪表盘"])


@router.get("/personal", summary="个人仪表盘数据")
def personal_dashboard(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return DashboardService.get_personal_dashboard(db, current_user.id)


@router.get("/admin", summary="管理员仪表盘数据")
def admin_dashboard(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if current_user.role != "admin":
        from fastapi import HTTPException
        raise HTTPException(status_code=403, detail="权限不足")
    return DashboardService.get_admin_dashboard(db)
