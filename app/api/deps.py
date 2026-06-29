from collections.abc import Generator

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import UnauthorizedException
from app.db.session import SessionLocal
from app.models.user import User
from app.services.auth import AuthService
from app.services.brokers import BrokerConnectionService
from app.services.market import MarketService
from app.services.market_data import MockMarketDataProvider

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_PREFIX}/auth/login")


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    return AuthService(db)


def get_broker_connection_service(
    db: Session = Depends(get_db),
) -> BrokerConnectionService:
    return BrokerConnectionService(db)


def get_market_service(db: Session = Depends(get_db)) -> MarketService:
    return MarketService(db=db, market_data_provider=MockMarketDataProvider())


def get_current_user(
    token: str = Depends(oauth2_scheme),
    auth_service: AuthService = Depends(get_auth_service),
) -> User:
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )
        email = payload.get("sub")
        if email is None:
            raise UnauthorizedException("Invalid authentication credentials")
    except JWTError as exc:
        raise UnauthorizedException("Invalid authentication credentials") from exc

    user = auth_service.get_user_by_email(email=email)
    if user is None:
        raise UnauthorizedException("User not found")
    return user
