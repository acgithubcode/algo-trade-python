from fastapi import APIRouter, Depends, Query, WebSocket, WebSocketDisconnect, status

from app.api.deps import get_current_user, get_market_service
from app.models.market import Instrument, Watchlist, WatchlistItem
from app.models.user import User
from app.schemas.market import (
    InstrumentRead,
    QuoteRead,
    WatchlistItemCreate,
    WatchlistItemRead,
    WatchlistRead,
)
from app.services.market import MarketService

router = APIRouter()


@router.get("/instruments/search", response_model=list[InstrumentRead])
def search_instruments(
    query: str = Query(min_length=1),
    market_service: MarketService = Depends(get_market_service),
    current_user: User = Depends(get_current_user),
) -> list[Instrument]:
    return market_service.search_instruments(query=query)


@router.get("/watchlist", response_model=WatchlistRead)
def get_watchlist(
    market_service: MarketService = Depends(get_market_service),
    current_user: User = Depends(get_current_user),
) -> Watchlist:
    return market_service.get_watchlist(user=current_user)


@router.post(
    "/watchlist/items",
    response_model=WatchlistItemRead,
    status_code=status.HTTP_201_CREATED,
)
def add_watchlist_item(
    payload: WatchlistItemCreate,
    market_service: MarketService = Depends(get_market_service),
    current_user: User = Depends(get_current_user),
) -> WatchlistItem:
    return market_service.add_watchlist_item(user=current_user, payload=payload)


@router.delete("/watchlist/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_watchlist_item(
    item_id: int,
    market_service: MarketService = Depends(get_market_service),
    current_user: User = Depends(get_current_user),
) -> None:
    market_service.delete_watchlist_item(user=current_user, item_id=item_id)


@router.get("/market/quote", response_model=QuoteRead)
def get_market_quote(
    symbol: str = Query(min_length=1),
    exchange: str = Query(default="NSE", min_length=1),
    market_service: MarketService = Depends(get_market_service),
    current_user: User = Depends(get_current_user),
) -> QuoteRead:
    return market_service.get_quote(symbol=symbol, exchange=exchange)


@router.websocket("/ws/market-data")
async def market_data_websocket(
    websocket: WebSocket,
    market_service: MarketService = Depends(get_market_service),
) -> None:
    await websocket.accept()
    symbols_param = websocket.query_params.get("symbols", "RELIANCE,TCS,INFY")
    exchange = websocket.query_params.get("exchange", "NSE")
    symbols = [symbol.strip().upper() for symbol in symbols_param.split(",")]
    instruments = market_service.get_stream_instruments(symbols=symbols, exchange=exchange)

    try:
        async for quotes in market_service.market_data_provider.stream_quotes(instruments):
            await websocket.send_json(
                {"quotes": [quote.model_dump(mode="json") for quote in quotes]},
            )
    except WebSocketDisconnect:
        return
