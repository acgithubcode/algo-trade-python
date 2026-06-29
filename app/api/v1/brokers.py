from fastapi import APIRouter, Depends

from app.api.deps import get_broker_connection_service, get_current_user
from app.models.broker import Broker
from app.models.user import User
from app.schemas.broker import (
    BrokerCallbackRequest,
    BrokerConnectRequest,
    BrokerConnectResponse,
    BrokerDisconnectRequest,
    BrokerMessageResponse,
    BrokerRead,
    BrokerStatusResponse,
)
from app.services.brokers import BrokerConnectionService

router = APIRouter()


@router.get("", response_model=list[BrokerRead])
def list_brokers(
    broker_service: BrokerConnectionService = Depends(get_broker_connection_service),
    current_user: User = Depends(get_current_user),
) -> list[Broker]:
    return broker_service.list_brokers()


@router.post("/connect", response_model=BrokerConnectResponse)
def connect_broker(
    payload: BrokerConnectRequest,
    broker_service: BrokerConnectionService = Depends(get_broker_connection_service),
    current_user: User = Depends(get_current_user),
) -> BrokerConnectResponse:
    return broker_service.connect(user=current_user, broker_name=payload.broker)


@router.post("/callback", response_model=BrokerMessageResponse)
def broker_callback(
    payload: BrokerCallbackRequest,
    broker_service: BrokerConnectionService = Depends(get_broker_connection_service),
    current_user: User = Depends(get_current_user),
) -> BrokerMessageResponse:
    return broker_service.callback(
        user=current_user,
        broker_name=payload.broker,
        request_token=payload.request_token,
    )


@router.get("/status", response_model=BrokerStatusResponse)
def broker_status(
    broker_service: BrokerConnectionService = Depends(get_broker_connection_service),
    current_user: User = Depends(get_current_user),
) -> BrokerStatusResponse:
    return broker_service.status(user=current_user)


@router.post("/disconnect", response_model=BrokerMessageResponse)
def disconnect_broker(
    payload: BrokerDisconnectRequest,
    broker_service: BrokerConnectionService = Depends(get_broker_connection_service),
    current_user: User = Depends(get_current_user),
) -> BrokerMessageResponse:
    return broker_service.disconnect(user=current_user, broker_name=payload.broker)
