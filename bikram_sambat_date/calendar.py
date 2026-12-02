"""Bikram Sambat text calendar formatting (Sunday-first, Nepali week layout)."""

from __future__ import annotations

import datetime as _dt

from ._converter import bs_to_ordinal, get_bs_month_days, to_devanagari_digits
from ._data import BS_DAYS_SUN_FIRST, BS_MONTHS_EN, BS_MONTHS_NP

_WEEK_HEADER_EN = "Sun Mon Tue Wed Thu Fri Sat"
_WEEK_HEADER_NP = "आईत सोम मंगल बुध बिही शुक्र शनि"
_LINE_WIDTH_EN = len(_WEEK_HEADER_EN)  # 27
_LINE_WIDTH_NP = len(_WEEK_HEADER_NP)  # 31


def _line_width(*, nepali: bool) -> int:
    return _LINE_WIDTH_NP if nepali else _LINE_WIDTH_EN


def monthrange(year: int, month: int) -> tuple[int, int]:
    """Return (first_weekday, num_days) for BS year/month (0=Monday .. 6=Sunday)."""
    num_days = get_bs_month_days(year, month)
    first_weekday = _dt.date.fromordinal(bs_to_ordinal(year, month, 1)).weekday()
    return first_weekday, num_days


def month(year: int, month: int, *, nepali: bool = False) -> str:
    """Return a formatted multi-line calendar string for a BS month."""
    first_mon_weekday, num_days = monthrange(year, month)
    # Convert Python weekday (0=Mon..6=Sun) to Sunday-first index (0=Sun..6=Sat).
    start_col = (first_mon_weekday + 1) % 7
    width = _line_width(nepali=nepali)

    if nepali:
        title = f"{BS_MONTHS_NP[month - 1]} {to_devanagari_digits(year)}".center(width)
        lines = [title, _WEEK_HEADER_NP]
    else:
        title = f"{BS_MONTHS_EN[month - 1]} {year}".center(width)
        lines = [title, _WEEK_HEADER_EN]

    cells = ("   ",) * start_col + tuple(
        f"{(to_devanagari_digits(day) if nepali else day):>3}"
        for day in range(1, num_days + 1)
    )

    for i in range(0, len(cells), 7):
        lines.append(" ".join(cells[i : i + 7]))

    return "\n".join(lines) + "\n"


def calendar(year: int, *, cols: int = 3, spacing: int = 4, nepali: bool = False) -> str:
    """Return a full-year BS calendar formatted in columns."""
    if cols < 1:
        raise ValueError("cols must be >= 1")
    width = _line_width(nepali=nepali)
    heading = (to_devanagari_digits(year) if nepali else str(year)).center(
        width * cols + spacing * (cols - 1)
    )
    sections: list[str] = [heading, ""]
    pad = " " * spacing

    for start_month in range(1, 13, cols):
        blocks = tuple(
            tuple(month(year, m, nepali=nepali).splitlines())
            for m in range(start_month, min(start_month + cols, 13))
        )
        max_rows = max(len(b) for b in blocks)
        for row_idx in range(max_rows):
            row_parts = tuple(
                (b[row_idx] if row_idx < len(b) else "").ljust(width)
                for b in blocks
            )
            sections.append(pad.join(row_parts).rstrip())
        sections.append("")

    return "\n".join(sections)


def prmonth(year: int, month_num: int, *, nepali: bool = False) -> None:
    """Print a BS month's calendar."""
    print(month(year, month_num, nepali=nepali), end="")


def prcal(year: int, *, cols: int = 3, spacing: int = 4, nepali: bool = False) -> None:
    """Print a BS year's calendar."""
    print(calendar(year, cols=cols, spacing=spacing, nepali=nepali), end="")


__all__ = (
    "BS_DAYS_SUN_FIRST",
    "calendar",
    "month",
    "monthrange",
    "prcal",
    "prmonth",
)
