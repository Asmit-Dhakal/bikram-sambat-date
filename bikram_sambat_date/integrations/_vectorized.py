"""Shared NumPy-vectorized BS <-> AD ordinal conversion utilities."""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

import numpy as np

from .._data import (
    BS_MONTH_DAYS_TABLE,
    MAX_AD_DATE,
    MAX_AD_ORDINAL,
    MAXYEAR,
    MIN_AD_DATE_EQ_BS_DATE,
    MIN_AD_ORDINAL,
    MINYEAR,
    MONTH_START_OFFSETS,
    YEAR_START_ORDINAL,
)
from .._datetime import _parse_iso_date_part
from .._datetime import date as bs_date

UNIX_EPOCH_ORDINAL = 719163  # datetime.date(1970, 1, 1).toordinal()

_YEAR_START_ARR = np.asarray(YEAR_START_ORDINAL, dtype=np.int64)
_MONTH_START_ARR = np.asarray(MONTH_START_OFFSETS, dtype=np.int64)
_MONTH_DAYS_ARR = np.asarray(BS_MONTH_DAYS_TABLE, dtype=np.int64)


def validate_errors_mode(errors: str) -> None:
    if errors not in ("raise", "coerce"):
        raise ValueError(f"errors must be 'raise' or 'coerce', got {errors!r}")


def ordinals_to_bs_arrays(
    ordinals: np.ndarray,
    valid_mask: np.ndarray,
    *,
    errors: str = "raise",
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Convert Gregorian ordinals to BS (year, month, day) NumPy arrays."""
    validate_errors_mode(errors)
    n = len(ordinals)
    years = np.zeros(n, dtype=np.int64)
    months = np.zeros(n, dtype=np.int64)
    days = np.zeros(n, dtype=np.int64)
    out_mask = valid_mask.copy()

    valid_idx = np.flatnonzero(out_mask)
    if len(valid_idx) == 0:
        return years, months, days, out_mask

    vals = ordinals[valid_idx]
    in_range = (vals >= MIN_AD_ORDINAL) & (vals <= MAX_AD_ORDINAL)
    if not bool(in_range.all()):
        if errors == "raise":
            raise ValueError(
                f"AD date out of supported BS range ({MIN_AD_DATE_EQ_BS_DATE}..{MAX_AD_DATE})"
            )
        out_mask[valid_idx[~in_range]] = False
        valid_idx = valid_idx[in_range]
        vals = vals[in_range]
        if len(vals) == 0:
            return years, months, days, out_mask

    year_idx = np.searchsorted(_YEAR_START_ARR, vals, side="right") - 1
    rem = vals - _YEAR_START_ARR[year_idx]
    mo_offsets = _MONTH_START_ARR[year_idx]
    bs_m = (rem[:, None] >= mo_offsets).sum(axis=1)
    bs_d = rem - mo_offsets[np.arange(len(vals)), bs_m - 1] + 1

    years[valid_idx] = MINYEAR + year_idx
    months[valid_idx] = bs_m
    days[valid_idx] = bs_d
    return years, months, days, out_mask


def format_bs_iso_list(
    years: np.ndarray,
    months: np.ndarray,
    days: np.ndarray,
    valid_mask: np.ndarray,
) -> list[str | None]:
    """Format BS component arrays into ISO 'YYYY-MM-DD' strings (None where masked)."""
    return [
        f"{y:04d}-{m:02d}-{d:02d}" if ok else None
        for y, m, d, ok in zip(
            years.tolist(),
            months.tolist(),
            days.tolist(),
            valid_mask.tolist(),
        )
    ]


def _is_missing(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, float) and np.isnan(value):
        return True
    # Avoid importing pandas just to detect pd.NA / pd.NaT.
    return type(value).__name__ in ("NAType", "NaTType")


def bs_values_to_ordinals(
    values: Iterable[Any],
    *,
    errors: str = "raise",
) -> tuple[np.ndarray, np.ndarray]:
    """Parse an iterable of BS ISO strings / bs.date objects into Gregorian ordinals."""
    validate_errors_mode(errors)
    items = list(values)
    n = len(items)
    years = np.zeros(n, dtype=np.int64)
    months = np.zeros(n, dtype=np.int64)
    days = np.zeros(n, dtype=np.int64)
    valid_mask = np.zeros(n, dtype=bool)
    ordinals = np.zeros(n, dtype=np.int64)

    for idx, val in enumerate(items):
        if _is_missing(val):
            continue
        if isinstance(val, bs_date):
            years[idx] = val.year
            months[idx] = val.month
            days[idx] = val.day
            valid_mask[idx] = True
            continue
        if isinstance(val, str):
            try:
                y, m, d = _parse_iso_date_part(val.strip())
            except ValueError:
                if errors == "raise":
                    raise
                continue
            years[idx] = y
            months[idx] = m
            days[idx] = d
            valid_mask[idx] = True
            continue
        if errors == "raise":
            raise TypeError(
                f"Expected BS ISO string or bikram_sambat_date.date, got {type(val).__name__}"
            )

    valid_idx = np.flatnonzero(valid_mask)
    if len(valid_idx) == 0:
        return ordinals, valid_mask

    vy = years[valid_idx]
    vm = months[valid_idx]
    vd = days[valid_idx]

    ym_ok = (vy >= MINYEAR) & (vy <= MAXYEAR) & (vm >= 1) & (vm <= 12)
    if not bool(ym_ok.all()):
        if errors == "raise":
            bad_pos = int(valid_idx[np.flatnonzero(~ym_ok)[0]])
            raise ValueError(
                f"BS date out of range at index {bad_pos}: "
                f"{years[bad_pos]:04d}-{months[bad_pos]:02d}-{days[bad_pos]:02d}"
            )
        valid_mask[valid_idx[~ym_ok]] = False
        valid_idx = valid_idx[ym_ok]
        if len(valid_idx) == 0:
            return ordinals, valid_mask
        vy = years[valid_idx]
        vm = months[valid_idx]
        vd = days[valid_idx]

    y_idx = vy - MINYEAR
    m_idx = vm - 1
    max_days = _MONTH_DAYS_ARR[y_idx, m_idx]
    d_ok = (vd >= 1) & (vd <= max_days)
    if not bool(d_ok.all()):
        if errors == "raise":
            bad_pos = int(valid_idx[np.flatnonzero(~d_ok)[0]])
            raise ValueError(
                f"Invalid BS day at index {bad_pos}: "
                f"{years[bad_pos]:04d}-{months[bad_pos]:02d}-{days[bad_pos]:02d}"
            )
        valid_mask[valid_idx[~d_ok]] = False
        valid_idx = valid_idx[d_ok]
        if len(valid_idx) == 0:
            return ordinals, valid_mask
        y_idx = y_idx[d_ok]
        m_idx = m_idx[d_ok]
        vd = vd[d_ok]

    ordinals[valid_idx] = _YEAR_START_ARR[y_idx] + _MONTH_START_ARR[y_idx, m_idx] + vd - 1
    return ordinals, valid_mask
