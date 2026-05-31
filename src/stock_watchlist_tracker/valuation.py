from __future__ import annotations


def tech_reasonableness(info: dict, close: float | None) -> tuple[int | None, str, str]:
    checks: list[tuple[bool, str]] = []
    forward_pe = _as_float(info.get("forwardPE"))
    trailing_pe = _as_float(info.get("trailingPE"))
    peg = _as_float(info.get("pegRatio"))
    ps = _as_float(info.get("priceToSalesTrailing12Months"))
    pb = _as_float(info.get("priceToBook"))
    low_52 = _as_float(info.get("fiftyTwoWeekLow"))
    high_52 = _as_float(info.get("fiftyTwoWeekHigh"))

    if forward_pe is not None:
        checks.append((forward_pe <= 35, f"Forward PE {forward_pe:.1f}"))
    elif trailing_pe is not None:
        checks.append((trailing_pe <= 40, f"PE {trailing_pe:.1f}"))
    if peg is not None:
        checks.append((peg <= 2.0, f"PEG {peg:.2f}"))
    if ps is not None:
        checks.append((ps <= 12, f"PS {ps:.1f}"))
    if pb is not None:
        checks.append((pb <= 12, f"PB {pb:.1f}"))
    if close is not None and low_52 is not None and high_52 is not None and high_52 > low_52:
        position = (close - low_52) / (high_52 - low_52)
        checks.append((position <= 0.75, f"52w position {position:.0%}"))

    if not checks:
        return None, "insufficient_data", "估值数据不足，暂不判断"

    score = round(sum(1 for ok, _ in checks if ok) / len(checks) * 100)
    detail = "；".join(text for _, text in checks)
    if score >= 75:
        return score, "reasonable", f"多数指标处于可接受区间：{detail}"
    if score >= 50:
        return score, "watch", f"部分指标偏贵，需要观察：{detail}"
    return score, "expensive", f"估值压力较高：{detail}"


def _as_float(value: object) -> float | None:
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None
