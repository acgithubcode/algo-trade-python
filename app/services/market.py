from sqlalchemy import or_, select
from sqlalchemy.orm import Session, joinedload

from app.core.exceptions import BadRequestException, NotFoundException
from app.models.market import Instrument, Watchlist, WatchlistItem
from app.models.user import User
from app.schemas.market import QuoteRead, WatchlistItemCreate
from app.services.market_data import MOCK_INSTRUMENTS, MarketDataProvider


class MarketService:
    def __init__(self, db: Session, market_data_provider: MarketDataProvider) -> None:
        self.db = db
        self.market_data_provider = market_data_provider

    def search_instruments(self, query: str) -> list[Instrument]:
        self._ensure_mock_instruments()
        normalized_query = query.strip()
        if not normalized_query:
            return []

        search_pattern = f"%{normalized_query}%"
        return list(
            self.db.scalars(
                select(Instrument)
                .where(
                    or_(
                        Instrument.symbol.ilike(search_pattern),
                        Instrument.name.ilike(search_pattern),
                    ),
                )
                .order_by(Instrument.exchange, Instrument.symbol)
                .limit(25),
            ).all(),
        )

    def get_watchlist(self, user: User) -> Watchlist:
        self._ensure_mock_instruments()
        return self._get_or_create_default_watchlist(user_id=user.id)

    def add_watchlist_item(self, user: User, payload: WatchlistItemCreate) -> WatchlistItem:
        self._ensure_mock_instruments()
        watchlist = self._get_or_create_default_watchlist(user_id=user.id)
        instrument = self._get_instrument(
            symbol=payload.symbol,
            exchange=payload.exchange,
        )

        existing_item = self.db.scalar(
            select(WatchlistItem).where(
                WatchlistItem.watchlist_id == watchlist.id,
                WatchlistItem.instrument_id == instrument.id,
            ),
        )
        if existing_item is not None:
            raise BadRequestException("Instrument is already in the watchlist")

        item = WatchlistItem(watchlist_id=watchlist.id, instrument_id=instrument.id)
        self.db.add(item)
        self.db.commit()
        return self._get_watchlist_item_for_user(user=user, item_id=item.id)

    def delete_watchlist_item(self, user: User, item_id: int) -> None:
        item = self._get_watchlist_item_for_user(user=user, item_id=item_id)
        self.db.delete(item)
        self.db.commit()

    def get_quote(self, symbol: str, exchange: str = "NSE") -> QuoteRead:
        self._ensure_mock_instruments()
        instrument = self._get_instrument(symbol=symbol, exchange=exchange)
        return self.market_data_provider.get_quote(instrument)

    def get_stream_instruments(
        self,
        symbols: list[str],
        exchange: str = "NSE",
    ) -> list[Instrument]:
        self._ensure_mock_instruments()
        instruments = [
            self._get_instrument(symbol=symbol, exchange=exchange)
            for symbol in symbols
            if symbol.strip()
        ]
        if instruments:
            return instruments
        return list(self.db.scalars(select(Instrument).limit(3)).all())

    def _ensure_mock_instruments(self) -> None:
        existing_tokens = set(self.db.scalars(select(Instrument.instrument_token)).all())
        for instrument_data in MOCK_INSTRUMENTS:
            if instrument_data["instrument_token"] not in existing_tokens:
                self.db.add(Instrument(**instrument_data))
        self.db.commit()

    def _get_or_create_default_watchlist(self, user_id: int) -> Watchlist:
        watchlist = self.db.scalar(
            select(Watchlist)
            .options(
                joinedload(Watchlist.items).joinedload(WatchlistItem.instrument),
            )
            .where(Watchlist.user_id == user_id, Watchlist.name == "Default"),
        )
        if watchlist is not None:
            return watchlist

        watchlist = Watchlist(user_id=user_id, name="Default")
        self.db.add(watchlist)
        self.db.commit()
        self.db.refresh(watchlist)
        return watchlist

    def _get_instrument(self, symbol: str, exchange: str) -> Instrument:
        instrument = self.db.scalar(
            select(Instrument).where(
                Instrument.symbol == symbol.strip().upper(),
                Instrument.exchange == exchange.strip().upper(),
            ),
        )
        if instrument is None:
            raise NotFoundException("Instrument not found")
        return instrument

    def _get_watchlist_item_for_user(self, user: User, item_id: int) -> WatchlistItem:
        item = self.db.scalar(
            select(WatchlistItem)
            .join(Watchlist)
            .options(joinedload(WatchlistItem.instrument))
            .where(
                WatchlistItem.id == item_id,
                Watchlist.user_id == user.id,
            ),
        )
        if item is None:
            raise NotFoundException("Watchlist item not found")
        return item
