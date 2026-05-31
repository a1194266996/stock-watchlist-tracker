from __future__ import annotations

import time
from datetime import datetime
from zoneinfo import ZoneInfo

from .models import Interval
from .services import StockWatchService


class SimpleScheduler:
    def __init__(self, service: StockWatchService, timezone: str) -> None:
        self.service = service
        self.timezone = ZoneInfo(timezone)
        self._last_run: dict[str, str] = {}

    def run_forever(self) -> None:
        while True:
            now = datetime.now(self.timezone)
            self._run_due(now)
            time.sleep(60)

    def _run_due(self, now: datetime) -> None:
        if 9 <= now.hour <= 16 and now.minute in (0, 30):
            self._collect_once("30m", now, Interval.half_hour)
        if 9 <= now.hour <= 16 and now.minute == 0:
            self._collect_once("1h", now, Interval.one_hour)
        if now.hour == 16 and now.minute == 10:
            self._collect_and_send_once("1d", now, Interval.day)
        if now.weekday() == 4 and now.hour == 16 and now.minute == 20:
            self._collect_and_send_once("1wk", now, Interval.week)
        if now.day == 1 and now.hour == 9 and now.minute == 20:
            self._collect_and_send_once("1mo", now, Interval.month)

    def _collect_once(self, key: str, now: datetime, interval: Interval) -> None:
        marker = now.strftime("%Y-%m-%d %H:%M")
        if self._last_run.get(key) == marker:
            return
        self.service.collect(interval)
        self._last_run[key] = marker

    def _collect_and_send_once(self, key: str, now: datetime, interval: Interval) -> None:
        self._collect_once(key, now, interval)
        self.service.send_report(interval)
