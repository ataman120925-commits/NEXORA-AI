"""
NEXORA — Auth Service
User registration, login, and token management.
"""
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from datetime import datetime, timezone
from app.models.user import User
from app.models.business import Business
from app.schemas.user import UserCreate, UserLogin
from app.utils.security import hash_password, verify_password, create_access_token


class AuthService:

    @staticmethod
    def register(db: Session, user_data: UserCreate) -> User:
        """Register a new user."""
        # Check if email already exists
        existing = db.query(User).filter(User.email == user_data.email).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Bu e-posta adresi zaten kayıtlı"
            )

        # Verify business exists
        business = db.query(Business).filter(Business.id == user_data.business_id).first()
        if not business:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="İşletme bulunamadı"
            )

        user = User(
            email=user_data.email,
            password_hash=hash_password(user_data.password),
            full_name=user_data.full_name,
            role=user_data.role,
            phone=user_data.phone,
            business_id=user_data.business_id,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def login(db: Session, credentials: UserLogin) -> dict:
        """Authenticate user and return token."""
        user = db.query(User).filter(User.email == credentials.email).first()
        if not user or not verify_password(credentials.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="E-posta veya şifre hatalı"
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Hesap devre dışı"
            )

        # Update last login
        user.last_login = datetime.now(timezone.utc)
        db.commit()

        token = create_access_token(data={"sub": str(user.id), "business_id": str(user.business_id)})
        return {"access_token": token, "token_type": "bearer", "user": user}

    @staticmethod
    def setup_initial(db: Session, business_name: str, email: str, password: str, full_name: str) -> dict:
        """
        Initial setup: create business + super admin user.
        Used when no businesses exist yet.
        """
        # Check if any business exists
        existing = db.query(Business).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Sistem zaten kurulmuş"
            )

        # Create business
        business = Business(name=business_name, type="general")
        db.add(business)
        db.flush()

        # Create super admin
        user = User(
            email=email,
            password_hash=hash_password(password),
            full_name=full_name,
            role="super_admin",
            business_id=business.id,
        )
        db.add(user)
        db.commit()
        db.refresh(user)

        token = create_access_token(data={"sub": str(user.id), "business_id": str(business.id)})
        return {"access_token": token, "token_type": "bearer", "user": user, "business": business}
