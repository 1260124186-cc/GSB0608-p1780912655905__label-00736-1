from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base


class AcceptanceRecord(Base):
    __tablename__ = "acceptance_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    workload_id = Column(Integer, ForeignKey("workload_records.id", ondelete="CASCADE"), unique=True, nullable=False)
    case_written_count = Column(Integer, nullable=False, default=0)
    issue_found_count = Column(Integer, nullable=False, default=0)
    regression_count = Column(Integer, nullable=False, default=0)

    workload = relationship("WorkloadRecord", back_populates="acceptance")
