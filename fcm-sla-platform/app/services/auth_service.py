from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.security import create_access_token, create_refresh_token, decode_token, hash_password, verify_password
from app.models.user import User
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse


class AuthService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def register(self, payload: RegisterRequest) -> User:
        existing = self.db.scalar(select(User).where((User.username == payload.username) | (User.email == payload.email)))
        if existing:
            raise ValueError("Username or email is already registered")
        user_count = self.db.scalar(select(func.count()).select_from(User)) or 0
        user = User(username=payload.username, email=str(payload.email), hashed_password=hash_password(payload.password), role="ADMIN" if user_count == 0 else "INVESTIGATOR")
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def login(self, payload: LoginRequest) -> TokenResponse:
        user = self.db.scalar(select(User).where(User.username == payload.username))
        if not user or not user.is_active or not verify_password(payload.password, user.hashed_password):
            raise ValueError("Invalid username or password")
        return TokenResponse(access_token=create_access_token(user.id), refresh_token=create_refresh_token(user.id))

    def refresh(self, refresh_token: str) -> TokenResponse:
        user_id = decode_token(refresh_token, "refresh")
        user = self.db.get(User, user_id) if user_id else None
        if not user or not user.is_active:
            raise ValueError("Invalid or expired refresh token")
        return TokenResponse(access_token=create_access_token(user.id), refresh_token=create_refresh_token(user.id))

