from __future__ import annotations

from .models import Sector, WatchStock


DEFAULT_BANK_STOCKS = [
    WatchStock(symbol="601166.SS", name="兴业银行", sector=Sector.bank, market="CN"),
    WatchStock(symbol="600036.SS", name="招商银行", sector=Sector.bank, market="CN"),
    WatchStock(symbol="601288.SS", name="农业银行", sector=Sector.bank, market="CN"),
    WatchStock(symbol="601328.SS", name="交通银行", sector=Sector.bank, market="CN"),
    WatchStock(symbol="601398.SS", name="工商银行", sector=Sector.bank, market="CN"),
    WatchStock(symbol="000001.SZ", name="平安银行", sector=Sector.bank, market="CN"),
    WatchStock(symbol="601939.SS", name="建设银行", sector=Sector.bank, market="CN"),
    WatchStock(symbol="601988.SS", name="中国银行", sector=Sector.bank, market="CN"),
    WatchStock(symbol="601658.SS", name="邮储银行", sector=Sector.bank, market="CN"),
    WatchStock(symbol="601009.SS", name="南京银行", sector=Sector.bank, market="CN"),
]
