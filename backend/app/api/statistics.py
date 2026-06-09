from fastapi import APIRouter, Depends, Query
from typing import Optional, List
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user
from app.schemas.workload import StatisticsResponse, TeamStatItem
from app.services.statistics_service import StatisticsService

router = APIRouter(prefix="/api/statistics", tags=["统计分析"])


@router.get("/personal", response_model=List[StatisticsResponse], summary="个人统计")
def personal_statistics(
    period: str = Query("week", pattern="^(week|month|quarter|year)$"),
    year: Optional[int] = Query(None),
    month: Optional[int] = Query(None, ge=1, le=12),
    quarter: Optional[int] = Query(None, ge=1, le=4),
    week_number: Optional[int] = Query(None, ge=1, le=53),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return StatisticsService.personal_stats(
        db, period, current_user.id, year=year, month=month,
        quarter=quarter, week_number=week_number,
    )


@router.get("/team", response_model=List[TeamStatItem], summary="团队统计汇总")
def team_statistics(
    period: str = Query("week", pattern="^(week|month|quarter|year)$"),
    year: Optional[int] = Query(None),
    month: Optional[int] = Query(None, ge=1, le=12),
    quarter: Optional[int] = Query(None, ge=1, le=4),
    week_number: Optional[int] = Query(None, ge=1, le=53),
    team: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return StatisticsService.team_stats(
        db, period, year=year, month=month, quarter=quarter,
        week_number=week_number, team=team,
    )


@router.get("/category", response_model=List[StatisticsResponse], summary="按工作类型分类统计")
def category_statistics(
    period: str = Query("week", pattern="^(week|month|quarter|year)$"),
    year: Optional[int] = Query(None),
    month: Optional[int] = Query(None, ge=1, le=12),
    quarter: Optional[int] = Query(None, ge=1, le=4),
    week_number: Optional[int] = Query(None, ge=1, le=53),
    user_id: Optional[int] = Query(None),
    team: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if current_user.role != "admin" and not user_id:
        user_id = current_user.id
    return StatisticsService.category_stats(
        db, period, year=year, month=month, quarter=quarter,
        week_number=week_number, user_id=user_id, team=team,
    )
