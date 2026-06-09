from sqlalchemy.orm import Session, joinedload
from fastapi import HTTPException, status
from loguru import logger
from datetime import date
from typing import Optional

from app.models.workload import WorkloadRecord
from app.models.jira import JiraRecord
from app.models.acceptance import AcceptanceRecord
from app.models.report import ReportRecord
from app.schemas.workload import WorkloadCreateRequest, WorkloadUpdateRequest, WorkloadResponse, ReportRecordSchema
from app.services.log_service import log_operation


class WorkloadService:

    @staticmethod
    def _to_response(record: WorkloadRecord) -> WorkloadResponse:
        from app.schemas.workload import JiraRecordSchema, AcceptanceRecordSchema
        resp = WorkloadResponse(
            id=record.id,
            user_id=record.user_id,
            username=record.user.username if record.user else None,
            real_name=record.user.real_name if record.user else None,
            team=record.user.team if record.user else None,
            week_start_date=record.week_start_date,
            year=record.year,
            week_number=record.week_number,
            status=record.status,
            created_at=record.created_at,
            updated_at=record.updated_at,
        )
        if record.jira:
            resp.jira = JiraRecordSchema.model_validate(record.jira)
        if record.acceptance:
            resp.acceptance = AcceptanceRecordSchema.model_validate(record.acceptance)
        if record.reports:
            resp.reports = [ReportRecordSchema.model_validate(r) for r in record.reports]
        return resp

    @staticmethod
    def create(db: Session, user_id: int, data: WorkloadCreateRequest, ip: str = None) -> WorkloadResponse:
        week_start = data.week_start_date
        iso_cal = week_start.isocalendar()
        year = iso_cal[0]
        week_number = iso_cal[1]

        existing = db.query(WorkloadRecord).filter(
            WorkloadRecord.user_id == user_id,
            WorkloadRecord.year == year,
            WorkloadRecord.week_number == week_number,
        ).first()
        if existing:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                detail=f"{year}年第{week_number}周的工作量记录已存在")

        record = WorkloadRecord(
            user_id=user_id,
            week_start_date=week_start,
            year=year,
            week_number=week_number,
            status="draft",
        )
        db.add(record)
        db.flush()

        if data.jira:
            jira = JiraRecord(workload_id=record.id, **data.jira.model_dump())
            db.add(jira)

        if data.acceptance:
            acc = AcceptanceRecord(workload_id=record.id, **data.acceptance.model_dump())
            db.add(acc)

        if data.reports:
            for rpt in data.reports:
                report = ReportRecord(
                    workload_id=record.id,
                    report_type=rpt.report_type,
                    version_name=rpt.version_name,
                    description=rpt.description,
                )
                db.add(report)

        db.commit()
        db.refresh(record)
        log_operation(db, user_id, "CREATE", "workload", record.id, ip_address=ip)
        logger.info(f"Workload created: user={user_id}, year={year}, week={week_number}")

        loaded = db.query(WorkloadRecord).options(
            joinedload(WorkloadRecord.user),
            joinedload(WorkloadRecord.jira),
            joinedload(WorkloadRecord.acceptance),
            joinedload(WorkloadRecord.reports),
        ).filter(WorkloadRecord.id == record.id).first()
        return WorkloadService._to_response(loaded)

    @staticmethod
    def update(db: Session, workload_id: int, user_id: int, data: WorkloadUpdateRequest,
               is_admin: bool = False, ip: str = None) -> WorkloadResponse:
        record = db.query(WorkloadRecord).options(
            joinedload(WorkloadRecord.jira),
            joinedload(WorkloadRecord.acceptance),
            joinedload(WorkloadRecord.reports),
            joinedload(WorkloadRecord.user),
        ).filter(WorkloadRecord.id == workload_id).first()

        if not record:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="工作量记录不存在")
        if not is_admin and record.user_id != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权修改他人记录")

        if data.status:
            record.status = data.status

        if data.jira is not None:
            if record.jira:
                for k, v in data.jira.model_dump().items():
                    setattr(record.jira, k, v)
            else:
                jira = JiraRecord(workload_id=record.id, **data.jira.model_dump())
                db.add(jira)

        if data.acceptance is not None:
            if record.acceptance:
                for k, v in data.acceptance.model_dump().items():
                    setattr(record.acceptance, k, v)
            else:
                acc = AcceptanceRecord(workload_id=record.id, **data.acceptance.model_dump())
                db.add(acc)

        if data.reports is not None:
            for old_rpt in record.reports:
                db.delete(old_rpt)
            db.flush()
            for rpt in data.reports:
                report = ReportRecord(
                    workload_id=record.id,
                    report_type=rpt.report_type,
                    version_name=rpt.version_name,
                    description=rpt.description,
                )
                db.add(report)

        db.commit()
        db.refresh(record)
        log_operation(db, user_id, "UPDATE", "workload", record.id, ip_address=ip)

        loaded = db.query(WorkloadRecord).options(
            joinedload(WorkloadRecord.user),
            joinedload(WorkloadRecord.jira),
            joinedload(WorkloadRecord.acceptance),
            joinedload(WorkloadRecord.reports),
        ).filter(WorkloadRecord.id == record.id).first()
        return WorkloadService._to_response(loaded)

    @staticmethod
    def get_by_id(db: Session, workload_id: int) -> WorkloadResponse:
        record = db.query(WorkloadRecord).options(
            joinedload(WorkloadRecord.user),
            joinedload(WorkloadRecord.jira),
            joinedload(WorkloadRecord.acceptance),
            joinedload(WorkloadRecord.reports),
        ).filter(WorkloadRecord.id == workload_id).first()
        if not record:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="工作量记录不存在")
        return WorkloadService._to_response(record)

    @staticmethod
    def get_list(db: Session, page: int = 1, size: int = 20, user_id: Optional[int] = None,
                 year: Optional[int] = None, week_number: Optional[int] = None,
                 team: Optional[str] = None, status_filter: Optional[str] = None):
        from app.models.user import User
        query = db.query(WorkloadRecord).options(
            joinedload(WorkloadRecord.user),
            joinedload(WorkloadRecord.jira),
            joinedload(WorkloadRecord.acceptance),
            joinedload(WorkloadRecord.reports),
        )
        if user_id:
            query = query.filter(WorkloadRecord.user_id == user_id)
        if year:
            query = query.filter(WorkloadRecord.year == year)
        if week_number:
            query = query.filter(WorkloadRecord.week_number == week_number)
        if status_filter:
            query = query.filter(WorkloadRecord.status == status_filter)
        if team:
            query = query.join(User).filter(User.team == team)

        total = query.count()
        items = query.order_by(WorkloadRecord.year.desc(), WorkloadRecord.week_number.desc()) \
            .offset((page - 1) * size).limit(size).all()
        return total, [WorkloadService._to_response(r) for r in items]

    @staticmethod
    def delete(db: Session, workload_id: int, user_id: int, is_admin: bool = False, ip: str = None):
        record = db.query(WorkloadRecord).filter(WorkloadRecord.id == workload_id).first()
        if not record:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="工作量记录不存在")
        if not is_admin and record.user_id != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权删除他人记录")
        db.delete(record)
        db.commit()
        log_operation(db, user_id, "DELETE", "workload", workload_id, ip_address=ip)
        logger.info(f"Workload deleted: id={workload_id} by user={user_id}")
