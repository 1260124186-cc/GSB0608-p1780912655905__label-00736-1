from sqlalchemy import Column, Integer, String, Date, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship
from app.core.database import Base


class WorkloadRecord(Base):
    __tablename__ = "workload_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    week_start_date = Column(Date, nullable=False, comment="周起始日期")
    year = Column(Integer, nullable=False)
    week_number = Column(Integer, nullable=False)
    status = Column(String(20), nullable=False, default="draft")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # relationships
    user = relationship("User", backref="workloads", lazy="joined")
    jira = relationship("JiraRecord", uselist=False, back_populates="workload", cascade="all, delete-orphan")
    acceptance = relationship("AcceptanceRecord", uselist=False, back_populates="workload", cascade="all, delete-orphan")
    reports = relationship("ReportRecord", back_populates="workload", cascade="all, delete-orphan")
