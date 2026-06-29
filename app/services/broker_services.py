from abc import ABC, abstractmethod

from app.models.broker import SupportedBroker


class BrokerService(ABC):
    broker: SupportedBroker

    @abstractmethod
    def build_auth_url(self, state: str) -> str:
        raise NotImplementedError

    @abstractmethod
    def exchange_request_token(self, request_token: str) -> str:
        raise NotImplementedError


class ZerodhaBrokerService(BrokerService):
    broker = SupportedBroker.ZERODHA

    def build_auth_url(self, state: str) -> str:
        return f"https://placeholder.local/zerodha/connect?state={state}"

    def exchange_request_token(self, request_token: str) -> str:
        return f"zerodha-placeholder-access-token:{request_token}"


class UpstoxBrokerService(BrokerService):
    broker = SupportedBroker.UPSTOX

    def build_auth_url(self, state: str) -> str:
        return f"https://placeholder.local/upstox/connect?state={state}"

    def exchange_request_token(self, request_token: str) -> str:
        return f"upstox-placeholder-access-token:{request_token}"


BROKER_SERVICE_REGISTRY: dict[SupportedBroker, BrokerService] = {
    SupportedBroker.ZERODHA: ZerodhaBrokerService(),
    SupportedBroker.UPSTOX: UpstoxBrokerService(),
}
