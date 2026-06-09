from datetime import date, timedelta, datetime
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, and_, case
from typing import Optional

from app.models.workload import WorkloadRecord
from app.models.jira import JiraRecord
from app.models.acceptance import AcceptanceRecord
from app.models.report import ReportRecord
from app.models.user import User
from app.models.operation_log import OperationLog


class DashboardService:

    @staticmethod
    def _get_current_week_start() -> date:
        today = date.today()
        return today - timedelta(days=today.weekday())

    @staticmethod
    def _get_current_year() -> int:
        return date.today().year

    @staticmethod
    def _get_current_week_number() -> int:
        return date.today().isocalendar()[1]

    @staticmethod
    def get_weekly_report_status(db: Session, user_id: int) -> dict:
        year = DashboardService._get_current_year()
        week_number = DashboardService._get_current_week_number()
        week_start = DashboardService._get_current_week_start()

        record = db.query(WorkloadRecord).filter(
            WorkloadRecord.user_id == user_id,
            WorkloadRecord.year == year,
            WorkloadRecord.week_number == week_number,
        ).first()

        if record is None:
            status = "未填写"
        elif record.status == "draft":
            status = "草稿"
        elif record.status == "submitted":
            status = "已提交"
        elif record.status == "approved":
            status = "已通过"
        else:
            status = "已提交"

        return {
            "status": status,
            "year": year,
            "week_number": week_number,
            "week_start_date": str(week_start),
        }

    @staticmethod
    def get_yearly_core_metrics(db: Session, user_id: int) -> dict:
        year = DashboardService._get_current_year()
        records = db.query(WorkloadRecord).options(
            joinedload(WorkloadRecord.jira),
            joinedload(WorkloadRecord.acceptance),
            joinedload(WorkloadRecord.reports),
        ).filter(
            WorkloadRecord.user_id == user_id,
            WorkloadRecord.year == year,
        ).all()

        jira_closed = 0
        jira_reopened = 0
        jira_new_issue = 0
        jira_new_suggestion = 0
        jira_new_case = 0
        jira_modified_case = 0
        jira_transferred = 0
        acc_case_written = 0
        acc_issue_found = 0
        acc_regression = 0
        report_write = 0
        report_revise = 0

        for r in records:
            if r.jira:
                jira_closed += r.jira.closed_count
                jira_reopened += r.jira.reopened_count
                jira_new_issue += r.jira.new_issue_count
                jira_new_suggestion += r.jira.new_suggestion_count
                jira_new_case += r.jira.new_case_count
                jira_modified_case += r.jira.modified_case_count
                jira_transferred += r.jira.transferred_count
            if r.acceptance:
                acc_case_written += r.acceptance.case_written_count
                acc_issue_found += r.acceptance.issue_found_count
                acc_regression += r.acceptance.regression_count
            if r.reports:
                for rpt in r.reports:
                    if rpt.report_type == "write":
                        report_write += 1
                    else:
                        report_revise += 1

        return {
            "year": year,
            "record_count": len(records),
            "jira_closed": jira_closed,
            "jira_reopened": jira_reopened,
            "jira_new_issue": jira_new_issue,
            "jira_new_suggestion": jira_new_suggestion,
            "jira_new_case": jira_new_case,
            "jira_modified_case": jira_modified_case,
            "jira_transferred": jira_transferred,
            "acc_case_written": acc_case_written,
            "acc_issue_found": acc_issue_found,
            "acc_regression": acc_regression,
            "report_write": report_write,
            "report_revise": report_revise,
        }

    @staticmethod
    def get_jira_closed_trend(db: Session, user_id: int, weeks: int = 8) -> list:
        today = date.today()
        results = []
        for i in range(weeks - 1, -1, -1):
            week_date = today - timedelta(weeks=i)
            week_start = week_date - timedelta(days=week_date.weekday())
            iso = week_start.isocalendar()
            year = iso[0]
            week_num = iso[1]

            jira_record = db.query(JiraRecord).join(
                WorkloadRecord, WorkloadRecord.id == JiraRecord.workload_id
            ).filter(
                WorkloadRecord.user_id == user_id,
                WorkloadRecord.year == year,
                WorkloadRecord.week_number == week_num,
            ).first()

            closed = jira_record.closed_count if jira_record else 0
            results.append({
                "label": f"W{str(week_num).zfill(2)}",
                "year": year,
                "week_number": week_num,
                "closed_count": closed,
            })
        return results

    @staticmethod
    def get_recent_operations(db: Session, user_id: int, limit: int = 5) -> list:
        logs = db.query(OperationLog).filter(
            OperationLog.user_id == user_id,
        ).order_by(OperationLog.created_at.desc()).limit(limit).all()

        return [
            {
                "id": log.id,
                "action": log.action,
                "resource": log.resource,
                "resource_id": log.resource_id,
                "detail": log.detail,
                "created_at": str(log.created_at) if log.created_at else None,
            }
            for log in logs
        ]

    @staticmethod
    def get_team_submission_rate(db: Session) -> dict:
        year = DashboardService._get_current_year()
        week_number = DashboardService._get_current_week_number()

        active_users = db.query(User).filter(User.is_active == 1).all()
        total_users = len(active_users)
        if total_users == 0:
            return {"submitted_count": 0, "total_count": 0, "rate": 0.0}

        submitted_count = 0
        for u in active_users:
            record = db.query(WorkloadRecord).filter(
                WorkloadRecord.user_id == u.id,
                WorkloadRecord.year == year,
                WorkloadRecord.week_number == week_number,
                WorkloadRecord.status.in_(["submitted", "approved"]),
            ).first()
            if record:
                submitted_count += 1

        rate = round(submitted_count / total_users * 100, 1)
        return {
            "submitted_count": submitted_count,
            "total_count": total_users,
            "rate": rate,
        }

    @staticmethod
    def get_team_submission_progress(db: Session) -> list:
        year = DashboardService._get_current_year()
        week_number = DashboardService._get_current_week_number()

        teams = db.query(User.team).filter(
            User.is_active == 1,
            User.team.isnot(None),
        ).distinct().all()

        results = []
        for (team_name,) in teams:
            team_users = db.query(User).filter(
                User.is_active == 1,
                User.team == team_name,
            ).all()
            total = len(team_users)
            if total == 0:
                continue
            submitted = 0
            for u in team_users:
                record = db.query(WorkloadRecord).filter(
                    WorkloadRecord.user_id == u.id,
                    WorkloadRecord.year == year,
                    WorkloadRecord.week_number == week_number,
                    WorkloadRecord.status.in_(["submitted", "approved"]),
                ).first()
                if record:
                    submitted += 1
            results.append({
                "team": team_name,
                "total": total,
                "submitted": submitted,
                "rate": round(submitted / total * 100, 1),
            })
        return sorted(results, key=lambda x: x["rate"], reverse=True)

    @staticmethod
    def get_pending_approvals(db: Session) -> int:
        year = DashboardService._get_current_year()
        week_number = DashboardService._get_current_week_number()

        count = db.query(WorkloadRecord).filter(
            WorkloadRecord.year == year,
            WorkloadRecord.week_number == week_number,
            WorkloadRecord.status == "submitted",
        ).count()
        return count

    @staticmethod
    def get_overdue_users(db: Session) -> list:
        year = DashboardService._get_current_year()
        week_number = DashboardService._get_current_week_number()

        active_users = db.query(User).filter(User.is_active == 1).all()
        overdue = []
        for u in active_users:
            record = db.query(WorkloadRecord).filter(
                WorkloadRecord.user_id == u.id,
                WorkloadRecord.year == year,
                WorkloadRecord.week_number == week_number,
            ).first()
            if record is None or record.status == "draft":
                overdue.append({
                    "user_id": u.id,
                    "real_name": u.real_name,
                    "team": u.team,
                    "status": "未填写" if record is None else "草稿",
                })
        return overdue

    @staticmethod
    def get_team_workload_trend(db: Session, days: int = 30) -> list:
        end_date = date.today()
        start_date = end_date - timedelta(days=days)

        records = db.query(
            WorkloadRecord.week_start_date,
            func.count(WorkloadRecord.id).label("record_count"),
        ).filter(
            WorkloadRecord.week_start_date >= start_date,
            WorkloadRecord.week_start_date <= end_date,
        ).group_by(
            WorkloadRecord.week_start_date,
        ).order_by(
            WorkloadRecord.week_start_date,
        ).all()

        return [
            {
                "date": str(r.week_start_date),
                "count": r.record_count,
            }
            for r in records
        ]
