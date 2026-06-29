from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class InstrumentRead(BaseModel):
    id: int
    symbol: str
    exchange: str
    instrument_token: str
    name: str

    model_config = ConfigDict(from_attributes=True)


class WatchlistItemCreate(BaseModel):
    symbol: str = Field(min_length=1, max_length=40)
    exchange: str = Field(default="NSE", min_length=1, max_length=20)


class WatchlistItemRead(BaseModel):
    id: int
    instrument: InstrumentRead
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class WatchlistRead(BaseModel):
    id: int
    name: str
    items: list[WatchlistItemRead]

    model_config = ConfigDict(from_attributes=True)


class QuoteRead(BaseModel):
    symbol: str
    exchange: str
    instrument_token: str
    name: str
    last_price: float
    change: float
    change_percent: float
    timestamp: datetime
