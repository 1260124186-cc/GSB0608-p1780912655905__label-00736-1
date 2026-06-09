from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user
from app.schemas.workload import ExportRequest
from app.services.export_service import ExportService

router = APIRouter(prefix="/api/export", tags=["数据导出"])


@router.post("/excel", summary="导出Excel")
def export_excel(req: ExportRequest, db: Session = Depends(get_db),
                 current_user=Depends(get_current_user)):
    user_id = None if current_user.role == "admin" else current_user.id
    output = ExportService.export_excel(db, req, user_id=user_id)
    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=workload_stats.xlsx"},
    )


@router.post("/pdf", summary="导出PDF")
def export_pdf(req: ExportRequest, db: Session = Depends(get_db),
               current_user=Depends(get_current_user)):
    user_id = None if current_user.role == "admin" else current_user.id
    output = ExportService.export_pdf(db, req, user_id=user_id)
    return StreamingResponse(
        output,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=workload_stats.pdf"},
    )
