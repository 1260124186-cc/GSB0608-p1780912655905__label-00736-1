from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, and_
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta, date
from loguru import logger

from app.models.workload import WorkloadRecord
from app.models.jira import JiraRecord
from app.models.acceptance import AcceptanceRecord
from app.models.report import ReportRecord
from app.models.user import User
from app.models.operation_log import OperationLog


class DashboardService:

    @staticmethod
    def _get_current_week_info():
        today = date.today()
        week_start = today - timedelta(days=today.weekday())
        year = week_start.year
        week_number = week_start.isocalendar()[1]
        return {
            "week_start": week_start,
            "year": year,
            "week_number": week_number,
        }

    @staticmethod
    def get_personal_dashboard(db: Session, user_id: int) -> Dict[str, Any]:
        week_info = DashboardService._get_current_week_info()
        current_year = datetime.now().year

        result = {}

        # 1. 本周周报状态
        current_week_workload = db.query(WorkloadRecord).filter(
            WorkloadRecord.user_id == user_id,
            WorkloadRecord.year == week_info["year"],
            WorkloadRecord.week_number == week_info["week_number"],
        ).first()

        if not current_week_workload:
            result["weekly_report_status"] = "not_filled"
        else:
            result["weekly_report_status"] = current_week_workload.status

        # 2. 本年度累计核心指标（包含草稿和已提交状态）
        year_workloads = db.query(WorkloadRecord).options(
            joinedload(WorkloadRecord.jira),
            joinedload(WorkloadRecord.acceptance),
            joinedload(WorkloadRecord.reports),
        ).filter(
            WorkloadRecord.user_id == user_id,
            WorkloadRecord.year == current_year,
            WorkloadRecord.status.in_(["draft", "submitted", "approved"]),
        ).all()

        jira_closed = 0
        acceptance_cases = 0
        report_count = 0
        for wl in year_workloads:
            if wl.jira:
                jira_closed += wl.jira.closed_count
            if wl.acceptance:
                acceptance_cases += wl.acceptance.case_written_count
            if wl.reports:
                report_count += len(wl.reports)

        result["yearly_metrics"] = {
            "jira_closed": jira_closed,
            "acceptance_cases": acceptance_cases,
            "report_count": report_count,
            "total_weeks": len(year_workloads),
        }

        # 3. 近 8 周 JIRA 关闭数
        eight_weeks_ago = week_info["week_start"] - timedelta(weeks=7)
        recent_workloads = db.query(WorkloadRecord).options(
            joinedload(WorkloadRecord.jira),
        ).filter(
            WorkloadRecord.user_id == user_id,
            WorkloadRecord.week_start_date >= eight_weeks_ago,
        ).order_by(WorkloadRecord.week_start_date).all()

        jira_trend = []
        for wl in recent_workloads:
            jira_trend.append({
                "week": f"{wl.year}-W{str(wl.week_number).zfill(2)}",
                "week_start": wl.week_start_date.isoformat(),
                "closed_count": wl.jira.closed_count if wl.jira else 0,
            })

        # 补全 8 周数据
        while len(jira_trend) < 8:
            prev_week = eight_weeks_ago + timedelta(weeks=len(jira_trend))
            jira_trend.insert(0, {
                "week": f"{prev_week.year}-W{str(prev_week.isocalendar()[1]).zfill(2)}",
                "week_start": prev_week.isoformat(),
                "closed_count": 0,
            })

        result["jira_trend"] = jira_trend[-8:]

        # 4. 最近 5 条操作动态
        recent_logs = db.query(OperationLog).filter(
            OperationLog.user_id == user_id,
        ).order_by(OperationLog.created_at.desc()).limit(5).all()

        result["recent_activities"] = [{
            "id": log.id,
            "action": log.action,
            "resource": log.resource,
            "resource_id": log.resource_id,
            "detail": log.detail,
            "created_at": log.created_at.isoformat() if log.created_at else None,
        } for log in recent_logs]

        return result

    @staticmethod
    def get_admin_dashboard(db: Session) -> Dict[str, Any]:
        week_info = DashboardService._get_current_week_info()
        current_year = datetime.now().year
        thirty_days_ago = date.today() - timedelta(days=30)

        result = {}

        # 1. 全团队本周提交率
        active_users = db.query(User).filter(User.is_active == 1).all()
        total_users = len(active_users)

        submitted_users = db.query(WorkloadRecord).filter(
            WorkloadRecord.year == week_info["year"],
            WorkloadRecord.week_number == week_info["week_number"],
            WorkloadRecord.status != "draft",
        ).all()
        submitted_count = len({wl.user_id for wl in submitted_users})

        result["weekly_submit_rate"] = {
            "total": total_users,
            "submitted": submitted_count,
            "rate": round(submitted_count / total_users * 100, 1) if total_users > 0 else 0,
        }

        # 2. 各团队提交进度
        team_stats = {}
        for user in active_users:
            team = user.team or "未分配"
            if team not in team_stats:
                team_stats[team] = {"total": 0, "submitted": 0}
            team_stats[team]["total"] += 1

        submitted_user_ids = {wl.user_id for wl in submitted_users}
        for user in active_users:
            if user.id in submitted_user_ids:
                team = user.team or "未分配"
                team_stats[team]["submitted"] += 1

        team_progress = []
        for team, stats in team_stats.items():
            team_progress.append({
                "team": team,
                "total": stats["total"],
                "submitted": stats["submitted"],
                "rate": round(stats["submitted"] / stats["total"] * 100, 1) if stats["total"] > 0 else 0,
            })
        team_progress.sort(key=lambda x: x["rate"], reverse=True)
        result["team_progress"] = team_progress

        # 3. 待审批数量
        pending_count = db.query(WorkloadRecord).filter(
            WorkloadRecord.status == "submitted",
        ).count()
        result["pending_approval_count"] = pending_count

        # 4. 逾期未提交人员名单
        # 假设周五下班前需要提交，今天如果是周六或周日，且未提交就算逾期
        today = date.today()
        is_weekend = today.weekday() >= 5
        overdue_users = []
        if is_weekend:
            submitted_ids = {wl.user_id for wl in submitted_users}
            for user in active_users:
                if user.id not in submitted_ids:
                    overdue_users.append({
                        "user_id": user.id,
                        "real_name": user.real_name,
                        "team": user.team,
                        "username": user.username,
                    })
        result["overdue_users"] = overdue_users

        # 5. 近 30 天团队工作量趋势（按周统计 JIRA 关闭总数）
        monthly_workloads = db.query(WorkloadRecord).options(
            joinedload(WorkloadRecord.jira),
        ).filter(
            WorkloadRecord.week_start_date >= thirty_days_ago,
        ).all()

        weekly_total = {}
        for wl in monthly_workloads:
            week_key = f"{wl.year}-W{str(wl.week_number).zfill(2)}"
            if week_key not in weekly_total:
                weekly_total[week_key] = {
                    "week": week_key,
                    "week_start": wl.week_start_date.isoformat(),
                    "jira_closed": 0,
                    "report_count": 0,
                    "record_count": 0,
                }
            if wl.jira:
                weekly_total[week_key]["jira_closed"] += wl.jira.closed_count
            if wl.reports:
                weekly_total[week_key]["report_count"] += len(wl.reports)
            weekly_total[week_key]["record_count"] += 1

        workload_trend = sorted(weekly_total.values(), key=lambda x: x["week_start"])
        result["workload_trend"] = workload_trend

        return result
