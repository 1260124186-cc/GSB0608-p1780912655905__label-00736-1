from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class WeeklyReportStatus(BaseModel):
    status: str = "not_filled"
    status_label: str = "未填写"
    week_start_date: Optional[str] = None
    workload_id: Optional[int] = None


class YearlyMetrics(BaseModel):
    jira_closed: int = 0
    acceptance_cases: int = 0
    reports_written: int = 0
    total_records: int = 0


class JiraWeeklyTrend(BaseModel):
    week: str
    closed_count: int = 0


class ActivityLog(BaseModel):
    id: int
    action: str
    resource: str
    detail: Optional[str] = None
    created_at: datetime
    action_label: str = ""


class TeamSubmissionRate(BaseModel):
    submitted_count: int = 0
    total_count: int = 0
    rate: float = 0.0


class TeamProgress(BaseModel):
    team_name: str
    submitted_count: int = 0
    total_count: int = 0
    rate: float = 0.0


class PendingApproval(BaseModel):
    count: int = 0


class OverdueUser(BaseModel):
    user_id: int
    real_name: str
    team: Optional[str] = None


class TeamWorkloadTrend(BaseModel):
    date: str
    total_workload: int = 0


class PersonalDashboard(BaseModel):
    weekly_status: WeeklyReportStatus
    yearly_metrics: YearlyMetrics
    jira_trend: List[JiraWeeklyTrend] = []
    recent_activities: List[ActivityLog] = []


class AdminDashboard(PersonalDashboard):
    team_submission_rate: TeamSubmissionRate
    team_progress: List[TeamProgress] = []
    pending_approvals: PendingApproval
    overdue_users: List[OverdueUser] = []
    team_workload_trend: List[TeamWorkloadTrend] = []
