"""Vectorized pandas Series converters for Bikram Sambat dates."""

from __future__ import annotations

from typing import Literal, overload

import numpy as np

try:
    import pandas as pd
except ImportError as exc:  # pragma: no cover
    raise ImportError(
        "pandas integration requires 'pandas>=2.0' and 'numpy>=1.24'. "
        "Install with: pip install 'bikram-sambat-date[pandas]'"
    ) from exc

from ._vectorized import (
    UNIX_EPOCH_ORDINAL,
    bs_values_to_ordinals,
    format_bs_iso_list,
    ordinals_to_bs_arrays,
)


@overload
def ad_to_bs_series(
    series: pd.Series,
    *,
    output: Literal["iso"] = "iso",
    errors: Literal["raise", "coerce"] = "raise",
) -> pd.Series: ...


@overload
def ad_to_bs_series(
    series: pd.Series,
    *,
    output: Literal["struct"],
    errors: Literal["raise", "coerce"] = "raise",
) -> pd.DataFrame: ...


def ad_to_bs_series(
    series: pd.Series,
    *,
    output: Literal["iso", "struct"] = "iso",
    errors: Literal["raise", "coerce"] = "raise",
) -> pd.Series | pd.DataFrame:
    """Convert a Gregorian pandas Series into BS ISO strings or a (year, month, day) DataFrame."""
    if output not in ("iso", "struct"):
        raise ValueError(f"output must be 'iso' or 'struct', got {output!r}")

    dt_series = pd.to_datetime(series, errors=errors)
    dt64_days = dt_series.to_numpy(dtype="datetime64[D]")
    valid_mask = ~np.isnat(dt64_days)

    ordinals = np.zeros(len(dt64_days), dtype=np.int64)
    if bool(valid_mask.any()):
        days_since_epoch = dt64_days[valid_mask].astype(np.int64)
        ordinals[valid_mask] = days_since_epoch + UNIX_EPOCH_ORDINAL

    years, months, days, out_mask = ordinals_to_bs_arrays(
        ordinals,
        valid_mask,
        errors=errors,
    )

    if output == "iso":
        formatted = format_bs_iso_list(years, months, days, out_mask)
        return pd.Series(formatted, index=series.index, name=series.name, dtype="object")

    return pd.DataFrame(
        {
            "year": pd.array(np.where(out_mask, years, pd.NA), dtype="Int64"),
            "month": pd.array(np.where(out_mask, months, pd.NA), dtype="Int64"),
            "day": pd.array(np.where(out_mask, days, pd.NA), dtype="Int64"),
        },
        index=series.index,
    )


def bs_to_ad_series(
    series: pd.Series,
    *,
    errors: Literal["raise", "coerce"] = "raise",
) -> pd.Series:
    """Convert a pandas Series of BS ISO strings / bs.date values to Gregorian datetime64."""
    ordinals, valid_mask = bs_values_to_ordinals(series.tolist(), errors=errors)
    dt64 = np.full(len(ordinals), np.datetime64("NaT", "D"), dtype="datetime64[D]")
    if bool(valid_mask.any()):
        dt64[valid_mask] = (ordinals[valid_mask] - UNIX_EPOCH_ORDINAL).astype("datetime64[D]")
    return pd.Series(pd.to_datetime(dt64), index=series.index, name=series.name)


__all__ = ("ad_to_bs_series", "bs_to_ad_series")
