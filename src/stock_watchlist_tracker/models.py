from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum


class Sector(StrEnum):
    bank = "bank"
    tech = "tech"
    other = "other"


class Interval(StrEnum):
    half_hour = "30m"
    one_hour = "1h"
    day = "1d"
    week = "1wk"
    month = "1mo"
    year = "1y"


@dataclass(frozen=True)
class WatchStock:
    symbol: str
    name: str
    sector: Sector
    market: str
    note: str = ""


@dataclass(frozen=True)
class MarketSnapshot:
    symbol: str
    interval: Interval
    captured_at: datetime
    open: float | None
    high: float | None
    low: float | None
    close: float | None
    previous_close: float | None
    volume: int | None
    change_pct: float | None
    dividend_yield: float | None
    dividend_rate: float | None
    trailing_pe: float | None
    forward_pe: float | None
    peg_ratio: float | None
    price_to_sales: float | None
    price_to_book: float | None
    fifty_two_week_low: float | None
    fifty_two_week_high: float | None
    reasonableness_score: int | None
    reasonableness_label: str | None
    reasonableness_summary: str | None
