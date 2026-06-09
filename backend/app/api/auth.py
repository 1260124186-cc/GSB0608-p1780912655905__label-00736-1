from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user
from app.schemas.user import LoginRequest, LoginResponse, UserCreate, UserResponse
from app.services.user_service import AuthService

router = APIRouter(prefix="/api/auth", tags=["认证"])


@router.post("/login", response_model=LoginResponse, summary="用户登录")
def login(req: LoginRequest, request: Request, db: Session = Depends(get_db)):
    ip = request.client.host if request.client else None
    result = AuthService.login(db, req.username, req.password, ip=ip)
    return LoginResponse(
        access_token=result["access_token"],
        token_type=result["token_type"],
        user=UserResponse.model_validate(result["user"]),
    )


@router.post("/register", response_model=UserResponse, summary="用户注册")
def register(data: UserCreate, db: Session = Depends(get_db)):
    user = AuthService.register(db, data)
    return UserResponse.model_validate(user)


@router.get("/me", response_model=UserResponse, summary="获取当前用户信息")
def get_me(current_user=Depends(get_current_user)):
    return UserResponse.model_validate(current_user)
