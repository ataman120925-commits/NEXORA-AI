"""
NEXORA — Auth Routes
Login, register, setup, and user profile endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.user import UserCreate, UserLogin, UserResponse, TokenResponse
from app.services.auth_service import AuthService
from app.middleware.auth_middleware import get_current_user
from app.models.user import User
from pydantic import BaseModel

router = APIRouter(prefix="/api/auth", tags=["Kimlik Doğrulama"])


class SetupRequest(BaseModel):
    business_name: str
    email: str
    password: str
    full_name: str


@router.post("/setup", summary="İlk kurulum — işletme + admin oluştur")
def setup(data: SetupRequest, db: Session = Depends(get_db)):
    """Initial system setup. Creates first business and super admin."""
    result = AuthService.setup_initial(db, data.business_name, data.email, data.password, data.full_name)
    return {
        "access_token": result["access_token"],
        "token_type": result["token_type"],
        "user": UserResponse.model_validate(result["user"]),
        "message": "Sistem başarıyla kuruldu!"
    }


@router.post("/register", response_model=UserResponse, summary="Yeni kullanıcı kaydı")
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register a new user (admin/staff)."""
    user = AuthService.register(db, user_data)
    return user


@router.post("/login", summary="Giriş yap")
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """Authenticate and get JWT token."""
    result = AuthService.login(db, credentials)
    return {
        "access_token": result["access_token"],
        "token_type": result["token_type"],
        "user": UserResponse.model_validate(result["user"])
    }


@router.get("/me", response_model=UserResponse, summary="Mevcut kullanıcı bilgisi")
def get_me(current_user: User = Depends(get_current_user)):
    """Get current authenticated user info."""
    return current_user
