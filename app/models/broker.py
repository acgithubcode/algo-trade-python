from datetime import UTC, datetime
from enum import StrEnum

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class SupportedBroker(StrEnum):
    ZERODHA = "ZERODHA"
    UPSTOX = "UPSTOX"


class Broker(Base):
    __tablename__ = "brokers"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[SupportedBroker] = mapped_column(
        Enum(SupportedBroker, name="supported_broker"),
        unique=True,
        index=True,
        nullable=False,
    )
    display_name: Mapped[str] = mapped_column(String(80), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        server_default=func.now(),
        nullable=False,
    )

    sessions: Mapped[list["BrokerSession"]] = relationship(back_populates="broker")


class BrokerSession(Base):
    __tablename__ = "broker_sessions"
    __table_args__ = (
        UniqueConstraint("user_id", "broker_id", name="uq_broker_sessions_user_broker"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    broker_id: Mapped[int] = mapped_column(
        ForeignKey("brokers.id"),
        nullable=False,
        index=True,
    )
    encrypted_access_token: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    is_connected: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    connected_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    disconnected_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
        server_default=func.now(),
        nullable=False,
    )

    broker: Mapped[Broker] = relationship(back_populates="sessions")
