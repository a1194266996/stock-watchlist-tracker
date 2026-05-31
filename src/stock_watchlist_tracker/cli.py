from __future__ import annotations

import typer
from rich.console import Console
from rich.table import Table

from .config import get_settings
from .models import Interval, Sector
from .scheduler import SimpleScheduler
from .services import StockWatchService

app = typer.Typer(help="Track watchlist moves, dividends, valuation, and Feishu reports.")
console = Console()


def _service() -> StockWatchService:
    return StockWatchService(get_settings())


@app.command()
def add(
    symbol: str,
    name: str = typer.Option(..., "--name", "-n"),
    sector: Sector = typer.Option(Sector.other, "--sector", "-s"),
    market: str = typer.Option("CN", "--market", "-m"),
    note: str = typer.Option("", "--note"),
) -> None:
    _service().add_stock(symbol, name, sector, market, note)
    console.print(f"[green]Saved[/green] {symbol.upper()}")


@app.command()
def remove(symbol: str) -> None:
    _service().remove_stock(symbol)
    console.print(f"[yellow]Removed[/yellow] {symbol.upper()}")


@app.command("list")
def list_stocks() -> None:
    table = Table("Symbol", "Name", "Sector", "Market", "Note")
    for stock in _service().storage.list_stocks():
        table.add_row(stock.symbol, stock.name, stock.sector.value, stock.market, stock.note)
    console.print(table)


@app.command()
def seed() -> None:
    count = _service().seed_default_banks()
    console.print(f"[green]Seeded[/green] {count} default bank stocks")


@app.command()
def collect(interval: Interval = typer.Option(Interval.day, "--interval", "-i")) -> None:
    result = _service().collect(interval)
    console.print(f"[green]Collected[/green] {result.saved}/{result.total} stocks at {interval.value}")
    for item in result.failed:
        console.print(f"[red]Failed[/red] {item}")


@app.command()
def report(interval: Interval = typer.Option(Interval.day, "--interval", "-i")) -> None:
    console.print(_service().report(interval))


@app.command()
def send(interval: Interval = typer.Option(Interval.day, "--interval", "-i")) -> None:
    text = _service().send_report(interval)
    console.print(text)
    console.print("[green]Sent to Feishu[/green]")


@app.command()
def run() -> None:
    settings = get_settings()
    console.print("[green]Scheduler started[/green]")
    SimpleScheduler(StockWatchService(settings), settings.timezone).run_forever()


if __name__ == "__main__":
    app()
