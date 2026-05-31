from __future__ import annotations

import sqlite3
from pathlib import Path

from .models import Interval, MarketSnapshot, Sector, WatchStock


class Storage:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                create table if not exists watchlist (
                    symbol text primary key,
                    name text not null,
                    sector text not null,
                    market text not null,
                    note text not null default '',
                    created_at text not null default current_timestamp
                );
                create table if not exists snapshots (
                    id integer primary key autoincrement,
                    symbol text not null,
                    interval text not null,
                    captured_at text not null,
                    open real,
                    high real,
                    low real,
                    close real,
                    previous_close real,
                    volume integer,
                    change_pct real,
                    dividend_yield real,
                    dividend_rate real,
                    trailing_pe real,
                    forward_pe real,
                    peg_ratio real,
                    price_to_sales real,
                    price_to_book real,
                    fifty_two_week_low real,
                    fifty_two_week_high real,
                    reasonableness_score integer,
                    reasonableness_label text,
                    reasonableness_summary text,
                    foreign key (symbol) references watchlist(symbol)
                );
                create index if not exists idx_snapshots_symbol_interval_time
                    on snapshots(symbol, interval, captured_at desc);
                """
            )

    def upsert_stock(self, stock: WatchStock) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                insert into watchlist(symbol, name, sector, market, note)
                values (?, ?, ?, ?, ?)
                on conflict(symbol) do update set
                    name = excluded.name,
                    sector = excluded.sector,
                    market = excluded.market,
                    note = excluded.note
                """,
                (stock.symbol.upper(), stock.name, stock.sector.value, stock.market, stock.note),
            )

    def remove_stock(self, symbol: str) -> None:
        with self._connect() as conn:
            conn.execute("delete from watchlist where symbol = ?", (symbol.upper(),))

    def list_stocks(self) -> list[WatchStock]:
        with self._connect() as conn:
            rows = conn.execute("select * from watchlist order by symbol").fetchall()
        return [
            WatchStock(
                symbol=row["symbol"],
                name=row["name"],
                sector=Sector(row["sector"]),
                market=row["market"],
                note=row["note"],
            )
            for row in rows
        ]

    def save_snapshot(self, snapshot: MarketSnapshot) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                insert into snapshots(
                    symbol, interval, captured_at, open, high, low, close, previous_close, volume,
                    change_pct, dividend_yield, dividend_rate, trailing_pe, forward_pe, peg_ratio,
                    price_to_sales, price_to_book, fifty_two_week_low, fifty_two_week_high,
                    reasonableness_score, reasonableness_label, reasonableness_summary
                )
                values (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    snapshot.symbol,
                    snapshot.interval.value,
                    snapshot.captured_at.isoformat(),
                    snapshot.open,
                    snapshot.high,
                    snapshot.low,
                    snapshot.close,
                    snapshot.previous_close,
                    snapshot.volume,
                    snapshot.change_pct,
                    snapshot.dividend_yield,
                    snapshot.dividend_rate,
                    snapshot.trailing_pe,
                    snapshot.forward_pe,
                    snapshot.peg_ratio,
                    snapshot.price_to_sales,
                    snapshot.price_to_book,
                    snapshot.fifty_two_week_low,
                    snapshot.fifty_two_week_high,
                    snapshot.reasonableness_score,
                    snapshot.reasonableness_label,
                    snapshot.reasonableness_summary,
                ),
            )

    def latest_snapshots(self, interval: Interval) -> list[sqlite3.Row]:
        with self._connect() as conn:
            return conn.execute(
                """
                select s.*, w.name, w.sector, w.market
                from snapshots s
                join watchlist w on w.symbol = s.symbol
                join (
                    select symbol, max(captured_at) captured_at
                    from snapshots
                    where interval = ?
                    group by symbol
                ) latest on latest.symbol = s.symbol and latest.captured_at = s.captured_at
                where s.interval = ?
                order by w.sector, s.symbol
                """,
                (interval.value, interval.value),
            ).fetchall()
