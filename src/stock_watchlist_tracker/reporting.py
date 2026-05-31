from __future__ import annotations

from datetime import datetime
from sqlite3 import Row

from .models import Interval


def build_report(interval: Interval, rows: list[Row]) -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [f"自选股{interval.value}报告 {now}", ""]
    if not rows:
        lines.append("暂无快照数据，请先运行 collect。")
        return "\n".join(lines)
    lines.extend(_format_table(rows))
    return "\n".join(lines)


def _format_table(rows: list[Row]) -> list[str]:
    table_rows = [
        [
            "代码",
            "名称",
            "最新价",
            "涨跌",
            "每股分红",
            "股息率",
        ]
    ]
    for row in rows:
        table_rows.append(
            [
                row["symbol"],
                row["name"],
                _fmt(row["close"]),
                _fmt_pct_plain(row["change_pct"]),
                _fmt(row["dividend_rate"]) if row["sector"] == "bank" else "-",
                _fmt_pct_plain(row["dividend_yield"]) if row["sector"] == "bank" else "-",
            ]
        )

    widths = [
        max(_display_width(line[index]) for line in table_rows)
        for index in range(len(table_rows[0]))
    ]
    rendered = ["```"]
    for index, row in enumerate(table_rows):
        rendered.append("  ".join(_pad(cell, widths[i]) for i, cell in enumerate(row)))
        if index == 0:
            rendered.append("  ".join("-" * width for width in widths))
    rendered.append("```")
    return rendered

def _fmt(value: object) -> str:
    return "N/A" if value is None else f"{float(value):.2f}"


def _fmt_pct(value: object) -> str:
    return "N/A" if value is None else f"{float(value):+.2f}%"


def _fmt_pct_plain(value: object) -> str:
    return "N/A" if value is None else f"{float(value):.2f}%"


def _display_width(text: str) -> int:
    return sum(2 if ord(char) > 127 else 1 for char in text)


def _pad(text: str, width: int) -> str:
    return text + " " * (width - _display_width(text))
