from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user, require_admin
from app.schemas.dashboard import PersonalDashboard, AdminDashboard
from app.services.dashboard_service import DashboardService

router = APIRouter(prefix="/api/dashboard", tags=["仪表盘"])


@router.get("/personal", response_model=PersonalDashboard, summary="个人仪表盘数据")
def get_personal_dashboard(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return DashboardService.get_personal_dashboard(db, current_user.id)


@router.get("/admin", response_model=AdminDashboard, summary="管理员仪表盘数据")
def get_admin_dashboard(
    db: Session = Depends(get_db),
    current_user=Depends(require_admin),
):
    return DashboardService.get_admin_dashboard(db, current_user.id)
