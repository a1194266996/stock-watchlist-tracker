from __future__ import annotations


# Annual cash dividend per A-share, tax included, in CNY.
# Current values use the 2025 full-year dividend plans/implementations.
ANNUAL_DIVIDEND_PER_SHARE = {
    "601166.SS": 1.0660,  # 兴业银行：2025 full-year total, 0.565 interim + 0.501 final.
    "600036.SS": 2.0160,  # 招商银行：2025 full-year total, 1.013 interim + 1.003 final.
    "601288.SS": 0.2495,  # 农业银行：2025 full-year total, 0.1195 interim + 0.1300 final.
    "601328.SS": 0.3247,  # 交通银行：2025 full-year total, 0.1563 interim + 0.1684 final.
    "601398.SS": 0.3103,  # 工商银行：2025 full-year total, 0.1414 interim + 0.1689 final.
    "000001.SZ": 0.5960,  # 平安银行：2025 full-year total, 0.236 interim + 0.360 final.
    "601939.SS": 0.3887,  # 建设银行：2025 full-year total, 0.1858 interim + 0.2029 final.
    "601988.SS": 0.2263,  # 中国银行：2025 full-year total, 0.1094 interim + 0.1169 final.
    "601658.SS": 0.2183,  # 邮储银行：2025 full-year total, 0.1230 interim + 0.0953 final.
    "601009.SS": 0.5300,  # 南京银行：2025 full-year total, 0.31 interim + 0.22 final.
}


def known_annual_dividend(symbol: str) -> float | None:
    return ANNUAL_DIVIDEND_PER_SHARE.get(symbol.upper())
