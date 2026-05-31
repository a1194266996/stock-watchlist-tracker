from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

import requests
import yfinance as yf

from .dividends import known_annual_dividend
from .models import Interval, MarketSnapshot, Sector, WatchStock
from .valuation import tech_reasonableness


PERIOD_BY_INTERVAL = {
    Interval.half_hour: "5d",
    Interval.one_hour: "1mo",
    Interval.day: "3mo",
    Interval.week: "1y",
    Interval.month: "5y",
    Interval.year: "10y",
}

YFINANCE_INTERVAL_BY_INTERVAL = {
    Interval.half_hour: "30m",
    Interval.one_hour: "1h",
    Interval.day: "1d",
    Interval.week: "1wk",
    Interval.month: "1mo",
    Interval.year: "3mo",
}


class MarketDataClient:
    def __init__(self, timezone: str) -> None:
        self.timezone = ZoneInfo(timezone)

    def fetch_snapshot(self, stock: WatchStock, interval: Interval) -> MarketSnapshot:
        if _is_cn_symbol(stock.symbol):
            return self._fetch_tencent_snapshot(stock, interval)

        try:
            return self._fetch_yfinance_snapshot(stock, interval)
        except Exception:
            raise

    def _fetch_yfinance_snapshot(self, stock: WatchStock, interval: Interval) -> MarketSnapshot:
        ticker = yf.Ticker(stock.symbol)
        history = ticker.history(
            period=PERIOD_BY_INTERVAL[interval],
            interval=YFINANCE_INTERVAL_BY_INTERVAL[interval],
            auto_adjust=False,
        )
        info = ticker.info or {}
        latest = history.tail(1)
        previous = history.tail(2).head(1) if len(history.index) >= 2 else latest

        close = _series_value(latest, "Close")
        previous_close = _series_value(previous, "Close")
        dividend_rate = _as_float(info.get("dividendRate"))
        dividend_rate = known_annual_dividend(stock.symbol) or dividend_rate
        dividend_yield = _normalize_yield(info.get("dividendYield"))
        if dividend_yield is None and dividend_rate is not None and close not in (None, 0):
            dividend_yield = dividend_rate / close * 100

        score = None
        label = None
        summary = None
        if stock.sector == Sector.tech:
            score, label, summary = tech_reasonableness(info, close)

        return MarketSnapshot(
            symbol=stock.symbol,
            interval=interval,
            captured_at=datetime.now(self.timezone),
            open=_series_value(latest, "Open"),
            high=_series_value(latest, "High"),
            low=_series_value(latest, "Low"),
            close=close,
            previous_close=previous_close,
            volume=_series_int(latest, "Volume"),
            change_pct=_change_pct(close, previous_close),
            dividend_yield=dividend_yield,
            dividend_rate=dividend_rate,
            trailing_pe=_as_float(info.get("trailingPE")),
            forward_pe=_as_float(info.get("forwardPE")),
            peg_ratio=_as_float(info.get("pegRatio")),
            price_to_sales=_as_float(info.get("priceToSalesTrailing12Months")),
            price_to_book=_as_float(info.get("priceToBook")),
            fifty_two_week_low=_as_float(info.get("fiftyTwoWeekLow")),
            fifty_two_week_high=_as_float(info.get("fiftyTwoWeekHigh")),
            reasonableness_score=score,
            reasonableness_label=label,
            reasonableness_summary=summary,
        )

    def _fetch_tencent_snapshot(self, stock: WatchStock, interval: Interval) -> MarketSnapshot:
        code = _to_tencent_code(stock.symbol)
        response = requests.get(f"https://qt.gtimg.cn/q={code}", timeout=10)
        response.raise_for_status()
        raw = response.text.split("=", 1)[1].strip().strip(";").strip('"')
        fields = raw.split("~")
        close = _field_float(fields, 3)
        previous_close = _field_float(fields, 4)
        dividend_rate = known_annual_dividend(stock.symbol)
        dividend_yield = dividend_rate / close * 100 if dividend_rate is not None and close not in (None, 0) else None

        return MarketSnapshot(
            symbol=stock.symbol,
            interval=interval,
            captured_at=datetime.now(self.timezone),
            open=_field_float(fields, 5),
            high=_field_float(fields, 33),
            low=_field_float(fields, 34),
            close=close,
            previous_close=previous_close,
            volume=_field_int(fields, 36),
            change_pct=_change_pct(close, previous_close),
            dividend_yield=dividend_yield,
            dividend_rate=dividend_rate,
            trailing_pe=_field_float(fields, 52),
            forward_pe=None,
            peg_ratio=None,
            price_to_sales=None,
            price_to_book=_field_float(fields, 46),
            fifty_two_week_low=_field_float(fields, 48),
            fifty_two_week_high=_field_float(fields, 47),
            reasonableness_score=None,
            reasonableness_label=None,
            reasonableness_summary=None,
        )


def _series_value(frame, column: str) -> float | None:
    if frame.empty or column not in frame:
        return None
    return _as_float(frame[column].iloc[-1])


def _series_int(frame, column: str) -> int | None:
    value = _series_value(frame, column)
    return int(value) if value is not None else None


def _field_float(fields: list[str], index: int) -> float | None:
    if index >= len(fields):
        return None
    return _as_float(fields[index])


def _field_int(fields: list[str], index: int) -> int | None:
    value = _field_float(fields, index)
    return int(value) if value is not None else None


def _change_pct(close: float | None, previous_close: float | None) -> float | None:
    if close is None or previous_close in (None, 0):
        return None
    return (close - previous_close) / previous_close * 100


def _normalize_yield(value: object) -> float | None:
    number = _as_float(value)
    if number is None:
        return None
    return number * 100 if number <= 1 else number


def _as_float(value: object) -> float | None:
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _is_cn_symbol(symbol: str) -> bool:
    return symbol.endswith((".SS", ".SZ"))


def _to_tencent_code(symbol: str) -> str:
    code, suffix = symbol.split(".", 1)
    prefix = "sh" if suffix == "SS" else "sz"
    return f"{prefix}{code}"
