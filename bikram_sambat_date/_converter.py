"""Core Bikram Sambat <-> Gregorian conversion and digit utilities."""

from __future__ import annotations

import datetime as _dt
from bisect import bisect_right

from ._data import (
    BS_MONTH_DAYS_TABLE,
    MAX_AD_DATE,
    MAX_AD_ORDINAL,
    MAXYEAR,
    MIN_AD_DATE_EQ_BS_DATE,
    MIN_AD_ORDINAL,
    MINYEAR,
    MONTH_START_OFFSETS,
    NEPALI_DIGITS,
    YEAR_START_ORDINAL,
)

_DEVANAGARI_TO_ASCII = str.maketrans("".join(NEPALI_DIGITS), "0123456789")
_ASCII_TO_DEVANAGARI = str.maketrans("0123456789", "".join(NEPALI_DIGITS))


def _check_int(value: object, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"'{name}' must be an integer, got {type(value).__name__}")
    return value


def get_bs_month_days(bs_year: int, bs_month: int) -> int:
    """Return the number of days in the given BS year and month."""
    bs_year = _check_int(bs_year, "year")
    bs_month = _check_int(bs_month, "month")
    if not (MINYEAR <= bs_year <= MAXYEAR):
        raise ValueError(f"year {bs_year} is out of range ({MINYEAR}..{MAXYEAR})")
    if not (1 <= bs_month <= 12):
        raise ValueError(f"month must be in 1..12, got {bs_month}")
    return BS_MONTH_DAYS_TABLE[bs_year - MINYEAR][bs_month - 1]


def get_bs_year_days(bs_year: int) -> int:
    """Return the total number of days in the given BS year."""
    bs_year = _check_int(bs_year, "year")
    if not (MINYEAR <= bs_year <= MAXYEAR):
        raise ValueError(f"year {bs_year} is out of range ({MINYEAR}..{MAXYEAR})")
    return sum(BS_MONTH_DAYS_TABLE[bs_year - MINYEAR])


def validate_bs_date(bs_year: int, bs_month: int, bs_day: int) -> tuple[int, int, int]:
    """Validate BS year, month, and day and return them as ints."""
    dim = get_bs_month_days(bs_year, bs_month)
    bs_day = _check_int(bs_day, "day")
    if not (1 <= bs_day <= dim):
        raise ValueError(
            f"day is out of range for BS {bs_year:04d}-{bs_month:02d} (1..{dim}), got {bs_day}"
        )
    return bs_year, bs_month, bs_day


def bs_day_of_year(bs_year: int, bs_month: int, bs_day: int) -> int:
    """Return the 1-based day of the BS year."""
    bs_year, bs_month, bs_day = validate_bs_date(bs_year, bs_month, bs_day)
    return MONTH_START_OFFSETS[bs_year - MINYEAR][bs_month - 1] + bs_day


def bs_to_ordinal(bs_year: int, bs_month: int, bs_day: int) -> int:
    """Convert a BS date to the corresponding proleptic Gregorian ordinal."""
    bs_year, bs_month, bs_day = validate_bs_date(bs_year, bs_month, bs_day)
    year_idx = bs_year - MINYEAR
    return (
        YEAR_START_ORDINAL[year_idx]
        + MONTH_START_OFFSETS[year_idx][bs_month - 1]
        + bs_day
        - 1
    )


def ordinal_to_bs(ordinal: int) -> tuple[int, int, int]:
    """Convert a proleptic Gregorian ordinal to a BS (year, month, day) tuple."""
    ordinal = _check_int(ordinal, "ordinal")
    if not (MIN_AD_ORDINAL <= ordinal <= MAX_AD_ORDINAL):
        raise ValueError(
            f"AD date out of supported BS range ({MIN_AD_DATE_EQ_BS_DATE}..{MAX_AD_DATE})"
        )
    year_idx = bisect_right(YEAR_START_ORDINAL, ordinal) - 1
    bs_year = MINYEAR + year_idx
    rem = ordinal - YEAR_START_ORDINAL[year_idx]
    for bs_month, dim in enumerate(BS_MONTH_DAYS_TABLE[year_idx], start=1):
        if rem < dim:
            return bs_year, bs_month, rem + 1
        rem -= dim
    raise AssertionError("Unreachable calendar state")  # pragma: no cover


def convert_bs_to_ad(bs_year: int, bs_month: int, bs_day: int) -> _dt.date:
    """Convert a Bikram Sambat date to a Gregorian datetime.date."""
    return _dt.date.fromordinal(bs_to_ordinal(bs_year, bs_month, bs_day))


def convert_ad_to_bs(ad_year: int, ad_month: int, ad_day: int) -> tuple[int, int, int]:
    """Convert a Gregorian (year, month, day) date to a BS (year, month, day) tuple."""
    ad_year = _check_int(ad_year, "year")
    ad_month = _check_int(ad_month, "month")
    ad_day = _check_int(ad_day, "day")
    ad_date = _dt.date(ad_year, ad_month, ad_day)
    return ordinal_to_bs(ad_date.toordinal())


def to_devanagari_digits(value: int | str) -> str:
    """Convert ASCII digits in a number or string into Devanagari digits."""
    return str(value).translate(_ASCII_TO_DEVANAGARI)


def from_devanagari_digits(text: str) -> str:
    """Convert Devanagari digits in a string into ASCII digits."""
    return text.translate(_DEVANAGARI_TO_ASCII)
