from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user, require_admin
from app.services.dashboard_service import DashboardService

router = APIRouter(prefix="/api/dashboard", tags=["仪表盘"])


@router.get("/personal", summary="仪表盘-个人视角")
def dashboard_personal(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return DashboardService.personal(db, current_user)


@router.get("/admin", summary="仪表盘-管理员视角")
def dashboard_admin(
    db: Session = Depends(get_db),
    admin=Depends(require_admin),
):
    return DashboardService.admin(db)
