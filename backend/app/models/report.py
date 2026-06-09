from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base


class ReportRecord(Base):
    __tablename__ = "report_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    workload_id = Column(Integer, ForeignKey("workload_records.id", ondelete="CASCADE"), nullable=False)
    report_type = Column(String(20), nullable=False, comment="write/revise")
    version_name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)

    workload = relationship("WorkloadRecord", back_populates="reports")
