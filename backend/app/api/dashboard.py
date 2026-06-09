from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import List
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user, require_admin
from app.services.dashboard_service import DashboardService
from app.models.dashboard_card_config import DashboardCardConfig

router = APIRouter(prefix="/api/dashboard", tags=["仪表盘"])


PERSONAL_CARDS = [
    {"key": "report_status", "label": "本周周报状态"},
    {"key": "yearly_metrics", "label": "本年度累计核心指标"},
    {"key": "jira_trend", "label": "近8周 JIRA 关闭数"},
    {"key": "recent_operations", "label": "最近操作动态"},
]

ADMIN_CARDS = [
    {"key": "submission_rate", "label": "全团队本周提交率"},
    {"key": "pending_approvals", "label": "待审批数量"},
    {"key": "overdue_users", "label": "逾期未提交人员"},
    {"key": "team_progress", "label": "各团队提交进度"},
    {"key": "overdue_list", "label": "逾期未提交人员名单"},
    {"key": "workload_trend", "label": "近30天团队工作量趋势"},
]


@router.get("/personal", summary="个人仪表盘数据")
def personal_dashboard(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    report_status = DashboardService.get_weekly_report_status(db, current_user.id)
    yearly_metrics = DashboardService.get_yearly_core_metrics(db, current_user.id)
    jira_trend = DashboardService.get_jira_closed_trend(db, current_user.id)
    recent_ops = DashboardService.get_recent_operations(db, current_user.id)

    return {
        "report_status": report_status,
        "yearly_metrics": yearly_metrics,
        "jira_trend": jira_trend,
        "recent_operations": recent_ops,
    }


@router.get("/admin", summary="管理员仪表盘数据")
def admin_dashboard(
    db: Session = Depends(get_db),
    current_user=Depends(require_admin),
):
    submission_rate = DashboardService.get_team_submission_rate(db)
    team_progress = DashboardService.get_team_submission_progress(db)
    pending_count = DashboardService.get_pending_approvals(db)
    overdue_users = DashboardService.get_overdue_users(db)
    workload_trend = DashboardService.get_team_workload_trend(db)

    return {
        "submission_rate": submission_rate,
        "team_progress": team_progress,
        "pending_approvals": pending_count,
        "overdue_users": overdue_users,
        "workload_trend": workload_trend,
    }


@router.get("/card-config", summary="获取卡片配置")
def get_card_config(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    configs = db.query(DashboardCardConfig).filter(
        DashboardCardConfig.user_id == current_user.id,
    ).order_by(DashboardCardConfig.sort_order).all()

    config_map = {c.card_key: {"visible": bool(c.visible), "sort_order": c.sort_order} for c in configs}

    all_cards = []
    if current_user.role == "admin":
        all_cards = PERSONAL_CARDS + ADMIN_CARDS
    else:
        all_cards = PERSONAL_CARDS

    result = []
    for idx, card in enumerate(all_cards):
        saved = config_map.get(card["key"])
        result.append({
            "key": card["key"],
            "label": card["label"],
            "visible": saved["visible"] if saved else True,
            "sort_order": saved["sort_order"] if saved is not None else idx,
        })
    result.sort(key=lambda x: x["sort_order"])
    return result


class CardConfigItem(BaseModel):
    key: str
    visible: bool
    sort_order: int


class CardConfigRequest(BaseModel):
    cards: List[CardConfigItem]


@router.put("/card-config", summary="保存卡片配置")
def save_card_config(
    req: CardConfigRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    for item in req.cards:
        existing = db.query(DashboardCardConfig).filter(
            DashboardCardConfig.user_id == current_user.id,
            DashboardCardConfig.card_key == item.key,
        ).first()
        if existing:
            existing.visible = 1 if item.visible else 0
            existing.sort_order = item.sort_order
        else:
            db.add(DashboardCardConfig(
                user_id=current_user.id,
                card_key=item.key,
                visible=1 if item.visible else 0,
                sort_order=item.sort_order,
            ))
    db.commit()

    return {"message": "保存成功"}
