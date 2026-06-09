from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import date, datetime


class JiraRecordSchema(BaseModel):
    closed_count: int = Field(0, ge=0, description="关闭数")
    reopened_count: int = Field(0, ge=0, description="重开数")
    new_suggestion_count: int = Field(0, ge=0, description="新增修改建议数")
    new_issue_count: int = Field(0, ge=0, description="新增问题数")
    new_case_count: int = Field(0, ge=0, description="新增用例数")
    modified_case_count: int = Field(0, ge=0, description="修改用例数")
    transferred_count: int = Field(0, ge=0, description="转现场数")
    transfer_reason: Optional[str] = Field(None, description="转现场原因")

    class Config:
        from_attributes = True


class AcceptanceRecordSchema(BaseModel):
    case_written_count: int = Field(0, ge=0, description="编写用例数")
    issue_found_count: int = Field(0, ge=0, description="发现问题数")
    regression_count: int = Field(0, ge=0, description="回归问题数")

    class Config:
        from_attributes = True


class ReportRecordSchema(BaseModel):
    id: Optional[int] = None
    report_type: str = Field(..., pattern="^(write|revise)$", description="write=编写/revise=修订")
    version_name: str = Field(..., min_length=1, max_length=100, description="版本名称")
    description: Optional[str] = Field(None, description="备注")

    class Config:
        from_attributes = True


# ---- 工作量创建/更新请求 ----
class WorkloadCreateRequest(BaseModel):
    week_start_date: date = Field(..., description="周起始日期(周一)")
    jira: Optional[JiraRecordSchema] = None
    acceptance: Optional[AcceptanceRecordSchema] = None
    reports: Optional[List[ReportRecordSchema]] = Field(default_factory=list)

    @field_validator("week_start_date")
    @classmethod
    def validate_monday(cls, v: date) -> date:
        if v.weekday() != 0:
            raise ValueError("week_start_date 必须是周一")
        return v


class WorkloadUpdateRequest(BaseModel):
    jira: Optional[JiraRecordSchema] = None
    acceptance: Optional[AcceptanceRecordSchema] = None
    reports: Optional[List[ReportRecordSchema]] = Field(default_factory=list)
    status: Optional[str] = Field(None, pattern="^(draft|submitted|approved)$")


# ---- 工作量响应 ----
class WorkloadResponse(BaseModel):
    id: int
    user_id: int
    username: Optional[str] = None
    real_name: Optional[str] = None
    team: Optional[str] = None
    week_start_date: date
    year: int
    week_number: int
    status: str
    jira: Optional[JiraRecordSchema] = None
    acceptance: Optional[AcceptanceRecordSchema] = None
    reports: List[ReportRecordSchema] = []
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class WorkloadListResponse(BaseModel):
    total: int
    items: List[WorkloadResponse]


# ---- 统计相关 ----
class StatQuery(BaseModel):
    period: str = Field("week", pattern="^(week|month|quarter|year)$", description="统计周期")
    year: Optional[int] = None
    month: Optional[int] = Field(None, ge=1, le=12)
    quarter: Optional[int] = Field(None, ge=1, le=4)
    week_number: Optional[int] = Field(None, ge=1, le=53)
    user_id: Optional[int] = None
    team: Optional[str] = None


class JiraSummary(BaseModel):
    closed_count: int = 0
    reopened_count: int = 0
    new_suggestion_count: int = 0
    new_issue_count: int = 0
    new_case_count: int = 0
    modified_case_count: int = 0
    transferred_count: int = 0


class AcceptanceSummary(BaseModel):
    case_written_count: int = 0
    issue_found_count: int = 0
    regression_count: int = 0


class ReportSummary(BaseModel):
    write_count: int = 0
    revise_count: int = 0


class StatisticsResponse(BaseModel):
    period: str
    label: str = ""
    jira: JiraSummary = JiraSummary()
    acceptance: AcceptanceSummary = AcceptanceSummary()
    report: ReportSummary = ReportSummary()
    record_count: int = 0


class TeamStatItem(BaseModel):
    user_id: int
    real_name: str
    team: Optional[str] = None
    jira: JiraSummary = JiraSummary()
    acceptance: AcceptanceSummary = AcceptanceSummary()
    report: ReportSummary = ReportSummary()
    record_count: int = 0


# ---- 导出请求 ----
class ExportRequest(BaseModel):
    format: str = Field("excel", pattern="^(excel|pdf)$")
    period: str = Field("week", pattern="^(week|month|quarter|year)$")
    year: Optional[int] = None
    month: Optional[int] = Field(None, ge=1, le=12)
    quarter: Optional[int] = Field(None, ge=1, le=4)
    week_number: Optional[int] = Field(None, ge=1, le=53)
    user_id: Optional[int] = None
    team: Optional[str] = None
    fields: Optional[List[str]] = Field(None, description="自定义导出字段")
