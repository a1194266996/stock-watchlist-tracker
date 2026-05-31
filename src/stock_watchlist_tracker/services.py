from __future__ import annotations

from .config import Settings
from .feishu import FeishuBot
from .market_data import MarketDataClient
from .models import Interval, Sector, WatchStock
from .reporting import build_report
from .results import CollectResult
from .seeds import DEFAULT_BANK_STOCKS
from .storage import Storage


class StockWatchService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.storage = Storage(settings.db_path)
        self.market = MarketDataClient(settings.timezone)

    def add_stock(self, symbol: str, name: str, sector: Sector, market: str, note: str = "") -> None:
        self.storage.upsert_stock(
            WatchStock(symbol=symbol.upper(), name=name, sector=sector, market=market, note=note)
        )

    def seed_default_banks(self) -> int:
        for stock in DEFAULT_BANK_STOCKS:
            self.storage.upsert_stock(stock)
        return len(DEFAULT_BANK_STOCKS)

    def remove_stock(self, symbol: str) -> None:
        self.storage.remove_stock(symbol)

    def collect(self, interval: Interval) -> CollectResult:
        stocks = self.storage.list_stocks()
        saved = 0
        failed: list[str] = []
        for stock in stocks:
            try:
                self.storage.save_snapshot(self.market.fetch_snapshot(stock, interval))
                saved += 1
            except Exception as exc:
                failed.append(f"{stock.symbol}: {exc}")
        return CollectResult(saved=saved, failed=failed)

    def report(self, interval: Interval) -> str:
        return build_report(interval, self.storage.latest_snapshots(interval))

    def send_report(self, interval: Interval) -> str:
        if not self.settings.feishu_webhook_url:
            raise RuntimeError("FEISHU_WEBHOOK_URL is not configured")
        text = self.report(interval)
        FeishuBot(self.settings.feishu_webhook_url, self.settings.feishu_secret).send_text(text)
        return text
