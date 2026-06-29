import asyncio
from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from datetime import UTC, datetime
from hashlib import sha256

from app.models.market import Instrument
from app.schemas.market import QuoteRead


MOCK_INSTRUMENTS = [
    {
        "symbol": "RELIANCE",
        "exchange": "NSE",
        "instrument_token": "NSE_RELIANCE",
        "name": "Reliance Industries",
    },
    {
        "symbol": "TCS",
        "exchange": "NSE",
        "instrument_token": "NSE_TCS",
        "name": "Tata Consultancy Services",
    },
    {
        "symbol": "INFY",
        "exchange": "NSE",
        "instrument_token": "NSE_INFY",
        "name": "Infosys",
    },
    {
        "symbol": "HDFCBANK",
        "exchange": "NSE",
        "instrument_token": "NSE_HDFCBANK",
        "name": "HDFC Bank",
    },
    {
        "symbol": "NIFTY50",
        "exchange": "NSE",
        "instrument_token": "NSE_NIFTY50",
        "name": "Nifty 50",
    },
    {
        "symbol": "BANKNIFTY",
        "exchange": "NSE",
        "instrument_token": "NSE_BANKNIFTY",
        "name": "Nifty Bank",
    },
    {
        "symbol": "AAPL",
        "exchange": "NASDAQ",
        "instrument_token": "NASDAQ_AAPL",
        "name": "Apple",
    },
]


class MarketDataProvider(ABC):
    @abstractmethod
    def get_quote(self, instrument: Instrument) -> QuoteRead:
        raise NotImplementedError

    @abstractmethod
    async def stream_quotes(
        self,
        instruments: list[Instrument],
    ) -> AsyncIterator[list[QuoteRead]]:
        raise NotImplementedError


class MockMarketDataProvider(MarketDataProvider):
    def get_quote(self, instrument: Instrument) -> QuoteRead:
        seed = int(
            sha256(f"{instrument.exchange}:{instrument.symbol}".encode()).hexdigest()[:8],
            16,
        )
        base_price = 100 + (seed % 250000) / 100
        change = ((seed % 1200) - 600) / 100
        change_percent = round((change / base_price) * 100, 2)

        return QuoteRead(
            symbol=instrument.symbol,
            exchange=instrument.exchange,
            instrument_token=instrument.instrument_token,
            name=instrument.name,
            last_price=round(base_price + change, 2),
            change=round(change, 2),
            change_percent=change_percent,
            timestamp=datetime.now(UTC),
        )

    async def stream_quotes(
        self,
        instruments: list[Instrument],
    ) -> AsyncIterator[list[QuoteRead]]:
        while True:
            yield [self.get_quote(instrument) for instrument in instruments]
            await asyncio.sleep(1)
