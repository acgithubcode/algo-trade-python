from sqlalchemy.orm import Session

from app.core.exceptions import BadRequestException, UnauthorizedException
from app.core.security import create_access_token, get_password_hash, verify_password
from app.models.user import User
from app.repositories.user import UserRepository
from app.schemas.auth import Token
from app.schemas.user import UserCreate


class AuthService:
    def __init__(self, db: Session) -> None:
        self.user_repository = UserRepository(db)

    def signup(self, payload: UserCreate) -> User:
        existing_user = self.user_repository.get_by_email(payload.email)
        if existing_user:
            raise BadRequestException("Email is already registered")

        return self.user_repository.create(
            name=payload.name,
            email=payload.email,
            password_hash=get_password_hash(payload.password),
        )

    def login(self, email: str, password: str) -> Token:
        user = self.user_repository.get_by_email(email)
        if user is None or not verify_password(password, user.password_hash):
            raise UnauthorizedException("Incorrect email or password")

        return Token(
            access_token=create_access_token(subject=user.email),
            token_type="bearer",
        )

    def get_user_by_email(self, email: str) -> User | None:
        return self.user_repository.get_by_email(email)
