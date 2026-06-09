from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from contextlib import asynccontextmanager
from loguru import logger

from app.core.config import settings
from app.core.database import engine, Base
from app.core.exceptions import global_exception_handler, http_exception_handler, validation_exception_handler
from app.core.logging_config import *  # noqa: 初始化日志配置

from app.api.auth import router as auth_router
from app.api.workloads import router as workload_router
from app.api.statistics import router as statistics_router
from app.api.export import router as export_router
from app.api.users import router as users_router
from app.api.dashboard import router as dashboard_router

# 确保所有模型被导入以便 create_all 能识别
from app.models import *  # noqa


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables ensured")

    # 确保默认管理员存在
    from app.core.database import SessionLocal
    from app.models.user import User
    from app.core.security import hash_password
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.username == "admin").first()
        if not admin:
            admin = User(
                username="admin",
                password_hash=hash_password("admin123"),
                real_name="系统管理员",
                role="admin",
                team="管理组",
            )
            db.add(admin)
            db.commit()
            logger.info("Default admin user created: admin / admin123")
        else:
            logger.info("Admin user already exists")
    finally:
        db.close()

    yield
    logger.info("Application shutdown")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局异常处理
app.add_exception_handler(Exception, global_exception_handler)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)

# 注册路由
app.include_router(auth_router)
app.include_router(workload_router)
app.include_router(statistics_router)
app.include_router(export_router)
app.include_router(users_router)
app.include_router(dashboard_router)


@app.get("/api/health", tags=["健康检查"])
def health_check():
    return {"status": "ok", "app": settings.APP_NAME, "version": settings.APP_VERSION}
