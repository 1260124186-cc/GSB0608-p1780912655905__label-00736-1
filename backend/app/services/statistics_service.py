from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, and_
from typing import Optional, List
from loguru import logger

from app.models.workload import WorkloadRecord
from app.models.jira import JiraRecord
from app.models.acceptance import AcceptanceRecord
from app.models.report import ReportRecord
from app.models.user import User
from app.schemas.workload import (
    StatisticsResponse, JiraSummary, AcceptanceSummary, ReportSummary, TeamStatItem
)


class StatisticsService:

    @staticmethod
    def _build_base_query(db: Session, year: Optional[int], user_id: Optional[int],
                          team: Optional[str]):
        query = db.query(WorkloadRecord).options(
            joinedload(WorkloadRecord.jira),
            joinedload(WorkloadRecord.acceptance),
            joinedload(WorkloadRecord.reports),
            joinedload(WorkloadRecord.user),
        )
        if year:
            query = query.filter(WorkloadRecord.year == year)
        if user_id:
            query = query.filter(WorkloadRecord.user_id == user_id)
        if team:
            query = query.join(User).filter(User.team == team)
        return query

    @staticmethod
    def _aggregate(records: list) -> dict:
        jira = JiraSummary()
        acceptance = AcceptanceSummary()
        report = ReportSummary()
        for r in records:
            if r.jira:
                jira.closed_count += r.jira.closed_count
                jira.reopened_count += r.jira.reopened_count
                jira.new_suggestion_count += r.jira.new_suggestion_count
                jira.new_issue_count += r.jira.new_issue_count
                jira.new_case_count += r.jira.new_case_count
                jira.modified_case_count += r.jira.modified_case_count
                jira.transferred_count += r.jira.transferred_count
            if r.acceptance:
                acceptance.case_written_count += r.acceptance.case_written_count
                acceptance.issue_found_count += r.acceptance.issue_found_count
                acceptance.regression_count += r.acceptance.regression_count
            if r.reports:
                for rpt in r.reports:
                    if rpt.report_type == "write":
                        report.write_count += 1
                    else:
                        report.revise_count += 1
        return {"jira": jira, "acceptance": acceptance, "report": report, "record_count": len(records)}

    @staticmethod
    def personal_stats(db: Session, period: str, user_id: int,
                       year: Optional[int] = None, month: Optional[int] = None,
                       quarter: Optional[int] = None, week_number: Optional[int] = None
                       ) -> List[StatisticsResponse]:
        query = StatisticsService._build_base_query(db, year, user_id, None)
        records = query.all()

        grouped = {}
        for r in records:
            key = StatisticsService._get_period_key(r, period)
            if key not in grouped:
                grouped[key] = []
            grouped[key].append(r)

        # 按period过滤
        if period == "week" and week_number:
            grouped = {k: v for k, v in grouped.items() if any(rec.week_number == week_number for rec in v)}
        if period == "month" and month:
            grouped = {k: v for k, v in grouped.items() if str(month).zfill(2) in k}
        if period == "quarter" and quarter:
            grouped = {k: v for k, v in grouped.items() if f"Q{quarter}" in k}

        results = []
        for key in sorted(grouped.keys(), reverse=True):
            agg = StatisticsService._aggregate(grouped[key])
            results.append(StatisticsResponse(period=period, label=key, **agg))
        return results

    @staticmethod
    def team_stats(db: Session, period: str, year: Optional[int] = None,
                   month: Optional[int] = None, quarter: Optional[int] = None,
                   week_number: Optional[int] = None, team: Optional[str] = None
                   ) -> List[TeamStatItem]:
        query = StatisticsService._build_base_query(db, year, None, team)
        records = query.all()

        # 按period过滤
        records = StatisticsService._filter_by_period(records, period, month, quarter, week_number)

        user_groups = {}
        for r in records:
            uid = r.user_id
            if uid not in user_groups:
                user_groups[uid] = {"user": r.user, "records": []}
            user_groups[uid]["records"].append(r)

        results = []
        for uid, data in user_groups.items():
            agg = StatisticsService._aggregate(data["records"])
            user = data["user"]
            results.append(TeamStatItem(
                user_id=uid,
                real_name=user.real_name if user else "",
                team=user.team if user else None,
                **agg,
            ))
        return sorted(results, key=lambda x: x.record_count, reverse=True)

    @staticmethod
    def category_stats(db: Session, period: str, year: Optional[int] = None,
                       month: Optional[int] = None, quarter: Optional[int] = None,
                       week_number: Optional[int] = None, user_id: Optional[int] = None,
                       team: Optional[str] = None) -> List[StatisticsResponse]:
        query = StatisticsService._build_base_query(db, year, user_id, team)
        records = query.all()
        records = StatisticsService._filter_by_period(records, period, month, quarter, week_number)

        grouped = {}
        for r in records:
            key = StatisticsService._get_period_key(r, period)
            if key not in grouped:
                grouped[key] = []
            grouped[key].append(r)

        results = []
        for key in sorted(grouped.keys(), reverse=True):
            agg = StatisticsService._aggregate(grouped[key])
            results.append(StatisticsResponse(period=period, label=key, **agg))
        return results

    @staticmethod
    def _get_period_key(record: WorkloadRecord, period: str) -> str:
        if period == "week":
            return f"{record.year}-W{str(record.week_number).zfill(2)}"
        elif period == "month":
            month = record.week_start_date.month
            return f"{record.year}-{str(month).zfill(2)}"
        elif period == "quarter":
            month = record.week_start_date.month
            q = (month - 1) // 3 + 1
            return f"{record.year}-Q{q}"
        else:
            return str(record.year)

    @staticmethod
    def _filter_by_period(records: list, period: str, month: Optional[int],
                          quarter: Optional[int], week_number: Optional[int]) -> list:
        filtered = records
        if period == "week" and week_number:
            filtered = [r for r in filtered if r.week_number == week_number]
        if period == "month" and month:
            filtered = [r for r in filtered if r.week_start_date.month == month]
        if period == "quarter" and quarter:
            filtered = [r for r in filtered if (r.week_start_date.month - 1) // 3 + 1 == quarter]
        return filtered
