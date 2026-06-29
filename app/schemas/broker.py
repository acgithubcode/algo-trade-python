from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.broker import SupportedBroker


class BrokerRead(BaseModel):
    name: SupportedBroker
    display_name: str
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class BrokerConnectRequest(BaseModel):
    broker: SupportedBroker


class BrokerConnectResponse(BaseModel):
    broker: SupportedBroker
    auth_url: str
    state: str


class BrokerCallbackRequest(BaseModel):
    broker: SupportedBroker
    request_token: str
    state: str | None = None


class BrokerStatusItem(BaseModel):
    broker: SupportedBroker
    connected: bool
    connected_at: datetime | None = None


class BrokerStatusResponse(BaseModel):
    brokers: list[BrokerStatusItem]


class BrokerDisconnectRequest(BaseModel):
    broker: SupportedBroker


class BrokerMessageResponse(BaseModel):
    broker: SupportedBroker
    connected: bool
    message: str
