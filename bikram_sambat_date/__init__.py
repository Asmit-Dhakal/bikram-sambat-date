"""Bikram Sambat date & datetime library for Python, compatible with nepali-datetime."""

from __future__ import annotations

from datetime import time, timedelta, timezone, tzinfo
from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as _pkg_version

from . import calendar
from ._converter import (
    convert_ad_to_bs,
    convert_bs_to_ad,
    from_devanagari_digits,
    get_bs_month_days,
    get_bs_year_days,
    to_devanagari_digits,
)
from ._data import (
    BS_DAYS_FULL_SUN_FIRST,
    BS_DAYS_NP_SUN_FIRST,
    BS_DAYS_SUN_FIRST,
    BS_MONTH_DAYS,
    BS_MONTHS_EN,
    BS_MONTHS_EN_ABBR,
    BS_MONTHS_NP,
    MAX_AD_DATE,
    MAXYEAR,
    MIN_AD_DATE_EQ_BS_DATE,
    MINYEAR,
    NEPALI_DIGITS,
    WEEKDAYS_EN,
    WEEKDAYS_EN_ABBR,
    WEEKDAYS_NP,
)
from ._datetime import date, datetime
from ._fiscal import fiscal_quarter, fiscal_year, fiscal_year_range, format_fiscal_year
from ._json import BSJSONEncoder, json_default
from ._timezone import NEPAL_TIME_UTC_OFFSET, NPT, UTC0545

try:
    __version__ = _pkg_version("bikram-sambat-date")
except PackageNotFoundError:  # pragma: no cover
    __version__ = "0.2.0"

__all__ = (
    "BS_DAYS_FULL_SUN_FIRST",
    "BS_DAYS_NP_SUN_FIRST",
    "BS_DAYS_SUN_FIRST",
    "BS_MONTHS_EN",
    "BS_MONTHS_EN_ABBR",
    "BS_MONTHS_NP",
    "BS_MONTH_DAYS",
    "MAXYEAR",
    "MAX_AD_DATE",
    "MINYEAR",
    "MIN_AD_DATE_EQ_BS_DATE",
    "NEPALI_DIGITS",
    "NEPAL_TIME_UTC_OFFSET",
    "NPT",
    "UTC0545",
    "WEEKDAYS_EN",
    "WEEKDAYS_EN_ABBR",
    "WEEKDAYS_NP",
    "BSJSONEncoder",
    "__version__",
    "calendar",
    "convert_ad_to_bs",
    "convert_bs_to_ad",
    "date",
    "datetime",
    "fiscal_quarter",
    "fiscal_year",
    "fiscal_year_range",
    "format_fiscal_year",
    "from_devanagari_digits",
    "get_bs_month_days",
    "get_bs_year_days",
    "json_default",
    "time",
    "timedelta",
    "timezone",
    "to_devanagari_digits",
    "tzinfo",
)
