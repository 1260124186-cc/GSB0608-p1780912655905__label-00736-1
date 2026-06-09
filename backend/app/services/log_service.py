from sqlalchemy.orm import Session
from loguru import logger
from app.models.operation_log import OperationLog


def log_operation(db: Session, user_id: int, action: str, resource: str,
                  resource_id: int = None, detail: str = None, ip_address: str = None):
    """记录操作日志"""
    try:
        log_entry = OperationLog(
            user_id=user_id,
            action=action,
            resource=resource,
            resource_id=resource_id,
            detail=detail,
            ip_address=ip_address,
        )
        db.add(log_entry)
        db.commit()
        logger.info(f"Operation log: user={user_id} action={action} resource={resource} id={resource_id}")
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to log operation: {e}")
