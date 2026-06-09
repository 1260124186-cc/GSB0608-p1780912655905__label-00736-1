from sqlalchemy.orm import Session, joinedload
from datetime import date, timedelta

from app.models.workload import WorkloadRecord
from app.models.user import User
from app.models.operation_log import OperationLog


class DashboardService:
    """仪表盘数据聚合服务"""

    SUBMITTED_STATUSES = ("submitted", "approved")

    @staticmethod
    def _monday(today: date) -> date:
        return today - timedelta(days=today.weekday())

    @staticmethod
    def _iso_yw(d: date):
        iso = d.isocalendar()
        return iso[0], iso[1]

    @staticmethod
    def _week_label(year: int, week: int) -> str:
        return f"{year}-W{str(week).zfill(2)}"

    # -------------- 个人视角 --------------
    @staticmethod
    def personal(db: Session, current_user):
        today = date.today()
        this_monday = DashboardService._monday(today)
        cur_year, cur_week = DashboardService._iso_yw(this_monday)

        # 1) 本周周报状态
        cur_record = db.query(WorkloadRecord).filter(
            WorkloadRecord.user_id == current_user.id,
            WorkloadRecord.year == cur_year,
            WorkloadRecord.week_number == cur_week,
        ).first()
        week_status = cur_record.status if cur_record else "empty"

        # 2) 本年度累计核心指标
        ytd_records = db.query(WorkloadRecord).options(
            joinedload(WorkloadRecord.jira),
            joinedload(WorkloadRecord.acceptance),
            joinedload(WorkloadRecord.reports),
        ).filter(
            WorkloadRecord.user_id == current_user.id,
            WorkloadRecord.year == today.year,
        ).all()

        ytd = {
            "jira_closed": 0,
            "jira_new_issue": 0,
            "acceptance_cases": 0,
            "report_total": 0,
            "record_count": len(ytd_records),
        }
        for r in ytd_records:
            if r.jira:
                ytd["jira_closed"] += r.jira.closed_count
                ytd["jira_new_issue"] += r.jira.new_issue_count
            if r.acceptance:
                ytd["acceptance_cases"] += r.acceptance.case_written_count
            if r.reports:
                ytd["report_total"] += len(r.reports)

        # 3) 近 8 周 JIRA 关闭数折线
        weeks_index = []
        for i in range(7, -1, -1):
            ref = this_monday - timedelta(weeks=i)
            y, w = DashboardService._iso_yw(ref)
            weeks_index.append((y, w))

        # 一次性查出范围内记录
        ws_records = db.query(WorkloadRecord).options(
            joinedload(WorkloadRecord.jira)
        ).filter(
            WorkloadRecord.user_id == current_user.id,
        ).all()
        rec_map = {(r.year, r.week_number): r for r in ws_records}
        jira_trend = []
        for (y, w) in weeks_index:
            r = rec_map.get((y, w))
            closed = r.jira.closed_count if (r and r.jira) else 0
            jira_trend.append({
                "label": DashboardService._week_label(y, w),
                "value": closed,
            })

        # 4) 最近 5 条本人操作动态
        logs = db.query(OperationLog).filter(
            OperationLog.user_id == current_user.id
        ).order_by(OperationLog.created_at.desc()).limit(5).all()
        recent_logs = [{
            "id": l.id,
            "action": l.action,
            "resource": l.resource,
            "resource_id": l.resource_id,
            "detail": l.detail,
            "created_at": l.created_at.isoformat() if l.created_at else None,
        } for l in logs]

        return {
            "week_label": DashboardService._week_label(cur_year, cur_week),
            "week_status": week_status,
            "ytd_year": today.year,
            "ytd": ytd,
            "jira_closed_trend": jira_trend,
            "recent_logs": recent_logs,
        }

    # -------------- 管理员视角 --------------
    @staticmethod
    def admin(db: Session):
        today = date.today()
        this_monday = DashboardService._monday(today)
        cur_year, cur_week = DashboardService._iso_yw(this_monday)

        # 启用的普通用户
        active_users = db.query(User).filter(
            User.is_active == 1,
            User.role != "admin",
        ).all()
        total_users = len(active_users)

        # 本周记录
        this_week_records = db.query(WorkloadRecord).filter(
            WorkloadRecord.year == cur_year,
            WorkloadRecord.week_number == cur_week,
        ).all()
        cur_submitted_uids = {
            r.user_id for r in this_week_records
            if r.status in DashboardService.SUBMITTED_STATUSES
        }
        submitted_count = sum(1 for u in active_users if u.id in cur_submitted_uids)
        rate = round(submitted_count / total_users * 100, 1) if total_users else 0.0

        # 各团队提交进度
        team_groups = {}
        for u in active_users:
            t = u.team or "未分组"
            team_groups.setdefault(t, []).append(u)
        team_progress = []
        for team, users in team_groups.items():
            sub = sum(1 for u in users if u.id in cur_submitted_uids)
            team_progress.append({
                "team": team,
                "submitted": sub,
                "total": len(users),
                "rate": round(sub / len(users) * 100, 1) if users else 0.0,
            })
        team_progress.sort(key=lambda x: x["rate"], reverse=True)

        # 待审批数量（status=submitted）
        pending_count = db.query(WorkloadRecord).filter(
            WorkloadRecord.status == "submitted"
        ).count()

        # 逾期未提交人员名单 - 上周仍未提交
        last_monday = this_monday - timedelta(weeks=1)
        ly, lw = DashboardService._iso_yw(last_monday)
        last_week_records = db.query(WorkloadRecord).filter(
            WorkloadRecord.year == ly,
            WorkloadRecord.week_number == lw,
        ).all()
        last_submitted_uids = {
            r.user_id for r in last_week_records
            if r.status in DashboardService.SUBMITTED_STATUSES
        }
        overdue_users = []
        for u in active_users:
            if u.id not in last_submitted_uids:
                overdue_users.append({
                    "id": u.id,
                    "real_name": u.real_name,
                    "username": u.username,
                    "team": u.team or "未分组",
                    "overdue_week": DashboardService._week_label(ly, lw),
                })

        # 近 30 天团队工作量趋势（按周聚合，覆盖最近 30 天的全部 ISO 周）
        # 30 天回溯起点 = 今天 - 29 天，向前取到周一对齐
        trend_start = today - timedelta(days=29)
        trend_start_monday = DashboardService._monday(trend_start)
        trend_weeks = []
        cursor = trend_start_monday
        while cursor <= this_monday:
            y, w = DashboardService._iso_yw(cursor)
            trend_weeks.append((y, w))
            cursor = cursor + timedelta(weeks=1)

        all_recent = db.query(WorkloadRecord).options(
            joinedload(WorkloadRecord.jira),
            joinedload(WorkloadRecord.acceptance),
            joinedload(WorkloadRecord.reports),
        ).filter(
            WorkloadRecord.year >= trend_weeks[0][0] - 1
        ).all()

        agg_map = {(y, w): {"jira_closed": 0, "acceptance_cases": 0, "report_total": 0}
                   for (y, w) in trend_weeks}
        for r in all_recent:
            key = (r.year, r.week_number)
            if key in agg_map:
                if r.jira:
                    agg_map[key]["jira_closed"] += r.jira.closed_count
                if r.acceptance:
                    agg_map[key]["acceptance_cases"] += r.acceptance.case_written_count
                if r.reports:
                    agg_map[key]["report_total"] += len(r.reports)

        workload_trend = []
        for (y, w) in trend_weeks:
            d = agg_map[(y, w)]
            workload_trend.append({
                "label": DashboardService._week_label(y, w),
                **d,
            })

        return {
            "week_label": DashboardService._week_label(cur_year, cur_week),
            "submission_rate": {
                "submitted": submitted_count,
                "total": total_users,
                "rate": rate,
            },
            "team_progress": team_progress,
            "pending_count": pending_count,
            "overdue_users": overdue_users,
            "workload_trend": workload_trend,
        }
