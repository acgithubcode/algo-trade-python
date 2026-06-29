from base64 import urlsafe_b64encode
from datetime import UTC, datetime
from hashlib import sha256
from secrets import token_urlsafe

from cryptography.fernet import Fernet
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import BadRequestException
from app.models.broker import Broker, BrokerSession, SupportedBroker
from app.models.user import User
from app.schemas.broker import (
    BrokerConnectResponse,
    BrokerMessageResponse,
    BrokerStatusItem,
    BrokerStatusResponse,
)
from app.services.broker_services import BROKER_SERVICE_REGISTRY


BROKER_DISPLAY_NAMES: dict[SupportedBroker, str] = {
    SupportedBroker.ZERODHA: "Zerodha",
    SupportedBroker.UPSTOX: "Upstox",
}


class BrokerConnectionService:
    def __init__(self, db: Session) -> None:
        self.db = db
        encryption_key = urlsafe_b64encode(sha256(settings.SECRET_KEY.encode()).digest())
        self.fernet = Fernet(encryption_key)

    def list_brokers(self) -> list[Broker]:
        self._ensure_supported_brokers()
        return list(self.db.scalars(select(Broker).order_by(Broker.name)).all())

    def connect(self, user: User, broker_name: SupportedBroker) -> BrokerConnectResponse:
        broker = self._get_broker(broker_name)
        service = BROKER_SERVICE_REGISTRY[broker_name]
        session = self._get_or_create_session(user_id=user.id, broker_id=broker.id)
        state = token_urlsafe(24)
        self.db.add(session)
        self.db.commit()

        return BrokerConnectResponse(
            broker=broker_name,
            auth_url=service.build_auth_url(state=state),
            state=state,
        )

    def callback(
        self,
        user: User,
        broker_name: SupportedBroker,
        request_token: str,
    ) -> BrokerMessageResponse:
        broker = self._get_broker(broker_name)
        service = BROKER_SERVICE_REGISTRY[broker_name]
        session = self._get_or_create_session(user_id=user.id, broker_id=broker.id)
        access_token = service.exchange_request_token(request_token=request_token)

        session.encrypted_access_token = self._encrypt(access_token)
        session.is_connected = True
        session.connected_at = datetime.now(UTC)
        session.disconnected_at = None
        self.db.add(session)
        self.db.commit()

        return BrokerMessageResponse(
            broker=broker_name,
            connected=True,
            message="Broker connected",
        )

    def status(self, user: User) -> BrokerStatusResponse:
        brokers = self.list_brokers()
        sessions = {
            session.broker_id: session
            for session in self.db.scalars(
                select(BrokerSession).where(BrokerSession.user_id == user.id),
            )
        }
        return BrokerStatusResponse(
            brokers=[
                BrokerStatusItem(
                    broker=broker.name,
                    connected=bool(sessions.get(broker.id) and sessions[broker.id].is_connected),
                    connected_at=sessions[broker.id].connected_at
                    if sessions.get(broker.id) and sessions[broker.id].is_connected
                    else None,
                )
                for broker in brokers
            ],
        )

    def disconnect(
        self,
        user: User,
        broker_name: SupportedBroker,
    ) -> BrokerMessageResponse:
        broker = self._get_broker(broker_name)
        session = self.db.scalar(
            select(BrokerSession).where(
                BrokerSession.user_id == user.id,
                BrokerSession.broker_id == broker.id,
            ),
        )
        if session is not None:
            session.encrypted_access_token = None
            session.is_connected = False
            session.disconnected_at = datetime.now(UTC)
            self.db.add(session)
            self.db.commit()

        return BrokerMessageResponse(
            broker=broker_name,
            connected=False,
            message="Broker disconnected",
        )

    def _get_broker(self, broker_name: SupportedBroker) -> Broker:
        self._ensure_supported_brokers()
        broker = self.db.scalar(select(Broker).where(Broker.name == broker_name))
        if broker is None:
            raise BadRequestException("Unsupported broker")
        return broker

    def _ensure_supported_brokers(self) -> None:
        existing_brokers = set(self.db.scalars(select(Broker.name)).all())
        for broker_name, display_name in BROKER_DISPLAY_NAMES.items():
            if broker_name not in existing_brokers:
                self.db.add(Broker(name=broker_name, display_name=display_name))
        self.db.commit()

    def _get_or_create_session(self, user_id: int, broker_id: int) -> BrokerSession:
        session = self.db.scalar(
            select(BrokerSession).where(
                BrokerSession.user_id == user_id,
                BrokerSession.broker_id == broker_id,
            ),
        )
        if session is not None:
            return session
        return BrokerSession(user_id=user_id, broker_id=broker_id)

    def _encrypt(self, value: str) -> str:
        return self.fernet.encrypt(value.encode()).decode()
