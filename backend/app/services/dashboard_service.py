from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, and_
from typing import List
from datetime import datetime, date, timedelta

from app.models.workload import WorkloadRecord
from app.models.jira import JiraRecord
from app.models.acceptance import AcceptanceRecord
from app.models.report import ReportRecord
from app.models.operation_log import OperationLog
from app.models.user import User
from app.schemas.dashboard import (
    WeeklyReportStatus, YearlyMetrics, JiraWeeklyTrend, ActivityLog,
    TeamSubmissionRate, TeamProgress, PendingApproval, OverdueUser,
    TeamWorkloadTrend, PersonalDashboard, AdminDashboard,
)


STATUS_LABELS = {
    "not_filled": "未填写",
    "draft": "草稿",
    "submitted": "已提交",
    "approved": "已通过",
}

ACTION_LABELS = {
    "LOGIN": "登录系统",
    "CREATE": "创建",
    "UPDATE": "更新",
    "DELETE": "删除",
    "SUBMIT": "提交",
    "APPROVE": "审批通过",
    "REJECT": "审批驳回",
}


class DashboardService:

    @staticmethod
    def _get_current_week_info():
        today = date.today()
        monday = today - timedelta(days=today.weekday())
        year = monday.isocalendar()[0]
        week_number = monday.isocalendar()[1]
        return monday, year, week_number

    @staticmethod
    def _get_week_status_label(status: str) -> str:
        return STATUS_LABELS.get(status, status)

    @staticmethod
    def _get_action_label(action: str) -> str:
        return ACTION_LABELS.get(action, action)

    @staticmethod
    def get_personal_dashboard(db: Session, user_id: int) -> PersonalDashboard:
        monday, year, week_number = DashboardService._get_current_week_info()

        weekly_workload = db.query(WorkloadRecord).filter(
            WorkloadRecord.user_id == user_id,
            WorkloadRecord.year == year,
            WorkloadRecord.week_number == week_number,
        ).options(joinedload(WorkloadRecord.jira)).first()

        if weekly_workload:
            weekly_status = WeeklyReportStatus(
                status=weekly_workload.status,
                status_label=DashboardService._get_week_status_label(weekly_workload.status),
                week_start_date=monday.isoformat(),
                workload_id=weekly_workload.id,
            )
        else:
            weekly_status = WeeklyReportStatus(
                status="not_filled",
                status_label="未填写",
                week_start_date=monday.isoformat(),
                workload_id=None,
            )

        yearly_records = db.query(WorkloadRecord).filter(
            WorkloadRecord.user_id == user_id,
            WorkloadRecord.year == year,
        ).options(
            joinedload(WorkloadRecord.jira),
            joinedload(WorkloadRecord.acceptance),
            joinedload(WorkloadRecord.reports),
        ).all()

        jira_closed = 0
        acceptance_cases = 0
        reports_written = 0
        for r in yearly_records:
            if r.jira:
                jira_closed += r.jira.closed_count
            if r.acceptance:
                acceptance_cases += r.acceptance.case_written_count
            if r.reports:
                reports_written += len(r.reports)

        yearly_metrics = YearlyMetrics(
            jira_closed=jira_closed,
            acceptance_cases=acceptance_cases,
            reports_written=reports_written,
            total_records=len(yearly_records),
        )

        eight_weeks_ago_monday = monday - timedelta(weeks=7)
        trend_records = db.query(WorkloadRecord).filter(
            WorkloadRecord.user_id == user_id,
            WorkloadRecord.week_start_date >= eight_weeks_ago_monday,
            WorkloadRecord.week_start_date <= monday,
        ).options(joinedload(WorkloadRecord.jira)).order_by(
            WorkloadRecord.week_start_date
        ).all()

        week_data = {}
        for r in trend_records:
            key = f"W{str(r.week_number).zfill(2)}"
            week_data[key] = r.jira.closed_count if r.jira else 0

        jira_trend = []
        for i in range(8):
            w_monday = monday - timedelta(weeks=7 - i)
            w_num = w_monday.isocalendar()[1]
            key = f"W{str(w_num).zfill(2)}"
            jira_trend.append(JiraWeeklyTrend(
                week=key,
                closed_count=week_data.get(key, 0),
            ))

        logs = db.query(OperationLog).filter(
            OperationLog.user_id == user_id,
        ).order_by(OperationLog.created_at.desc()).limit(5).all()

        recent_activities = [
            ActivityLog(
                id=log.id,
                action=log.action,
                resource=log.resource,
                detail=log.detail,
                created_at=log.created_at,
                action_label=DashboardService._get_action_label(log.action),
            )
            for log in logs
        ]

        return PersonalDashboard(
            weekly_status=weekly_status,
            yearly_metrics=yearly_metrics,
            jira_trend=jira_trend,
            recent_activities=recent_activities,
        )

    @staticmethod
    def get_admin_dashboard(db: Session, admin_user_id: int) -> AdminDashboard:
        monday, year, week_number = DashboardService._get_current_week_info()

        personal = DashboardService.get_personal_dashboard(db, admin_user_id)

        active_users = db.query(User).filter(User.is_active == 1).all()
        total_count = len(active_users)

        submitted_users = db.query(WorkloadRecord.user_id).filter(
            WorkloadRecord.year == year,
            WorkloadRecord.week_number == week_number,
            WorkloadRecord.status.in_(["submitted", "approved"]),
        ).distinct().all()
        submitted_count = len(submitted_users)

        rate = round(submitted_count / total_count * 100, 1) if total_count > 0 else 0.0
        team_submission_rate = TeamSubmissionRate(
            submitted_count=submitted_count,
            total_count=total_count,
            rate=rate,
        )

        teams = {}
        for u in active_users:
            t = u.team or "未分组"
            if t not in teams:
                teams[t] = {"total": 0, "submitted": 0}
            teams[t]["total"] += 1

        for (uid,) in submitted_users:
            user = db.query(User).get(uid)
            if user:
                t = user.team or "未分组"
                if t in teams:
                    teams[t]["submitted"] += 1

        team_progress = []
        for team_name, data in teams.items():
            team_rate = round(data["submitted"] / data["total"] * 100, 1) if data["total"] > 0 else 0.0
            team_progress.append(TeamProgress(
                team_name=team_name,
                submitted_count=data["submitted"],
                total_count=data["total"],
                rate=team_rate,
            ))
        team_progress.sort(key=lambda x: x.rate)

        pending_count = db.query(WorkloadRecord).filter(
            WorkloadRecord.status == "submitted",
        ).count()
        pending_approvals = PendingApproval(count=pending_count)

        submitted_user_ids = {uid for (uid,) in submitted_users}
        overdue_users = []
        for u in active_users:
            if u.id not in submitted_user_ids:
                overdue_users.append(OverdueUser(
                    user_id=u.id,
                    real_name=u.real_name,
                    team=u.team,
                ))

        thirty_days_ago = monday - timedelta(days=29)
        start_monday = thirty_days_ago - timedelta(days=thirty_days_ago.weekday())

        recent_workloads = db.query(WorkloadRecord).filter(
            WorkloadRecord.week_start_date >= start_monday,
            WorkloadRecord.week_start_date <= monday,
            WorkloadRecord.status.in_(["submitted", "approved"]),
        ).options(
            joinedload(WorkloadRecord.jira),
            joinedload(WorkloadRecord.acceptance),
            joinedload(WorkloadRecord.reports),
        ).all()

        week_workload = {}
        for r in recent_workloads:
            ws = r.week_start_date.date() if hasattr(r.week_start_date, 'date') else r.week_start_date
            ws_str = ws.isoformat()
            count = 0
            if r.jira:
                count += r.jira.closed_count
            if r.acceptance:
                count += r.acceptance.case_written_count
            if r.reports:
                count += len(r.reports)
            week_workload[ws_str] = week_workload.get(ws_str, 0) + count

        team_workload_trend = []
        cursor = start_monday
        while cursor <= monday:
            team_workload_trend.append(TeamWorkloadTrend(
                date=cursor.isoformat()[5:],
                total_workload=week_workload.get(cursor.isoformat(), 0),
            ))
            cursor += timedelta(days=7)

        return AdminDashboard(
            weekly_status=personal.weekly_status,
            yearly_metrics=personal.yearly_metrics,
            jira_trend=personal.jira_trend,
            recent_activities=personal.recent_activities,
            team_submission_rate=team_submission_rate,
            team_progress=team_progress,
            pending_approvals=pending_approvals,
            overdue_users=overdue_users,
            team_workload_trend=team_workload_trend,
        )
