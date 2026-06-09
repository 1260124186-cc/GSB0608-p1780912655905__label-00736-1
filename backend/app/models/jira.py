from sqlalchemy import Column, Integer, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base


class JiraRecord(Base):
    __tablename__ = "jira_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    workload_id = Column(Integer, ForeignKey("workload_records.id", ondelete="CASCADE"), unique=True, nullable=False)
    closed_count = Column(Integer, nullable=False, default=0)
    reopened_count = Column(Integer, nullable=False, default=0)
    new_suggestion_count = Column(Integer, nullable=False, default=0)
    new_issue_count = Column(Integer, nullable=False, default=0)
    new_case_count = Column(Integer, nullable=False, default=0)
    modified_case_count = Column(Integer, nullable=False, default=0)
    transferred_count = Column(Integer, nullable=False, default=0)
    transfer_reason = Column(Text, nullable=True)

    workload = relationship("WorkloadRecord", back_populates="jira")
