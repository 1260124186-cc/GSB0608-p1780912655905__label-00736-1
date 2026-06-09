from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from loguru import logger
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from app.core.security import hash_password, verify_password, create_access_token
from app.services.log_service import log_operation


class AuthService:

    @staticmethod
    def register(db: Session, data: UserCreate) -> User:
        existing = db.query(User).filter(User.username == data.username).first()
        if existing:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="用户名已存在")
        user = User(
            username=data.username,
            password_hash=hash_password(data.password),
            real_name=data.real_name,
            team=data.team,
            role="user",
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        logger.info(f"User registered: {user.username} (id={user.id})")
        return user

    @staticmethod
    def login(db: Session, username: str, password: str, ip: str = None) -> dict:
        user = db.query(User).filter(User.username == username).first()
        if not user or not verify_password(password, user.password_hash):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户名或密码错误")
        if not user.is_active:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="账号已被禁用")
        token = create_access_token(data={"sub": str(user.id), "role": user.role})
        log_operation(db, user.id, "LOGIN", "user", user.id, ip_address=ip)
        return {"access_token": token, "token_type": "bearer", "user": user}

    @staticmethod
    def change_password(db: Session, user: User, old_password: str, new_password: str):
        if not verify_password(old_password, user.password_hash):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="原密码错误")
        user.password_hash = hash_password(new_password)
        db.commit()
        logger.info(f"User password changed: {user.username}")


class UserService:

    @staticmethod
    def get_users(db: Session, page: int = 1, size: int = 20, team: str = None, keyword: str = None):
        query = db.query(User)
        if team:
            query = query.filter(User.team == team)
        if keyword:
            query = query.filter(
                (User.username.contains(keyword)) | (User.real_name.contains(keyword))
            )
        total = query.count()
        items = query.order_by(User.id.desc()).offset((page - 1) * size).limit(size).all()
        return total, items

    @staticmethod
    def update_user(db: Session, user_id: int, data: UserUpdate, operator_id: int) -> User:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(user, key, value)
        db.commit()
        db.refresh(user)
        log_operation(db, operator_id, "UPDATE", "user", user_id, detail=str(update_data))
        return user

    @staticmethod
    def toggle_status(db: Session, user_id: int, operator_id: int) -> User:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")
        if user.role == "admin":
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="系统管理员不可禁用")
        user.is_active = 0 if user.is_active else 1
        db.commit()
        db.refresh(user)
        log_operation(db, operator_id, "UPDATE", "user", user_id,
                      detail=f"is_active -> {user.is_active}")
        return user
