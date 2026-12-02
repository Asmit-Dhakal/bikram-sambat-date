"""Nepali fiscal year helpers (Shrawan 1 through Ashad end)."""

from __future__ import annotations

from ._converter import _check_int, get_bs_month_days, to_devanagari_digits
from ._data import MAXYEAR, MINYEAR
from ._datetime import date


def _require_bs_date(d: object) -> date:
    if not isinstance(d, date):
        raise TypeError(f"Expected bikram_sambat_date.date, got {type(d).__name__}")
    return d


def fiscal_year(d: date) -> tuple[int, int]:
    """Return the Nepali fiscal year (start_year, end_year) for a BS date."""
    return _require_bs_date(d).fiscal_year()


def fiscal_quarter(d: date) -> int:
    """Return the Nepali fiscal quarter (1..4) for a BS date (Q1 starts Shrawan 1)."""
    return _require_bs_date(d).fiscal_quarter()


def fiscal_year_range(start_year: int) -> tuple[date, date]:
    """Return (start_date, end_date) for the Nepali fiscal year starting in start_year."""
    start = _check_int(start_year, "start_year")
    end = start + 1
    if start < MINYEAR or end > MAXYEAR:
        raise ValueError(
            f"fiscal year {start}/{end} is out of supported range ({MINYEAR}..{MAXYEAR})"
        )
    return (date(start, 4, 1), date(end, 3, get_bs_month_days(end, 3)))


def format_fiscal_year(
    d_or_fy: date | tuple[int, int],
    *,
    sep: str = "/",
    short: bool = True,
    nepali: bool = False,
) -> str:
    """Format a BS date's fiscal year or (start_year, end_year) tuple (e.g. '2083/84')."""
    if isinstance(d_or_fy, date):
        start_year, end_year = fiscal_year(d_or_fy)
    elif isinstance(d_or_fy, tuple) and len(d_or_fy) == 2:
        start_year = _check_int(d_or_fy[0], "start_year")
        end_year = _check_int(d_or_fy[1], "end_year")
        if end_year != start_year + 1 or start_year < 0:
            raise ValueError(
                f"Invalid fiscal year tuple {d_or_fy!r}; expected (year, year + 1)"
            )
    else:
        raise TypeError(
            "Expected bikram_sambat_date.date or (start_year, end_year) tuple, "
            f"got {type(d_or_fy).__name__}"
        )

    end_str = f"{end_year % 100:02d}" if short else f"{end_year:04d}"
    text = f"{start_year:04d}{sep}{end_str}"
    return to_devanagari_digits(text) if nepali else text
