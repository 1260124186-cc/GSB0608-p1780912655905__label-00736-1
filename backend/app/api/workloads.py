from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user
from app.schemas.workload import (
    WorkloadCreateRequest, WorkloadUpdateRequest, WorkloadResponse, WorkloadListResponse
)
from app.services.workload_service import WorkloadService

router = APIRouter(prefix="/api/workloads", tags=["工作量录入"])


@router.post("", response_model=WorkloadResponse, summary="创建周工作量记录")
def create_workload(data: WorkloadCreateRequest, request: Request,
                    db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    ip = request.client.host if request.client else None
    return WorkloadService.create(db, current_user.id, data, ip=ip)


@router.put("/{workload_id}", response_model=WorkloadResponse, summary="更新工作量记录")
def update_workload(workload_id: int, data: WorkloadUpdateRequest, request: Request,
                    db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    ip = request.client.host if request.client else None
    is_admin = current_user.role == "admin"
    return WorkloadService.update(db, workload_id, current_user.id, data, is_admin=is_admin, ip=ip)


@router.get("", response_model=WorkloadListResponse, summary="查询工作量列表")
def list_workloads(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    user_id: int = Query(None),
    year: int = Query(None),
    week_number: int = Query(None),
    team: str = Query(None),
    status: str = Query(None),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    # 非管理员只能查看自己的
    if current_user.role != "admin" and not user_id:
        user_id = current_user.id
    total, items = WorkloadService.get_list(
        db, page, size, user_id=user_id, year=year,
        week_number=week_number, team=team, status_filter=status,
    )
    return WorkloadListResponse(total=total, items=items)


@router.get("/{workload_id}", response_model=WorkloadResponse, summary="查询单条工作量详情")
def get_workload(workload_id: int, db: Session = Depends(get_db),
                 current_user=Depends(get_current_user)):
    return WorkloadService.get_by_id(db, workload_id)


@router.delete("/{workload_id}", summary="删除工作量记录")
def delete_workload(workload_id: int, request: Request,
                    db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    ip = request.client.host if request.client else None
    is_admin = current_user.role == "admin"
    WorkloadService.delete(db, workload_id, current_user.id, is_admin=is_admin, ip=ip)
    return {"code": 200, "message": "删除成功"}
