"""Vectorized Polars Series converters for Bikram Sambat dates."""

from __future__ import annotations

from typing import Literal

import numpy as np

try:
    import polars as pl
except ImportError as exc:  # pragma: no cover
    raise ImportError(
        "Polars integration requires 'polars>=0.20' and 'numpy>=1.24'. "
        "Install with: pip install 'bikram-sambat-date[polars]'"
    ) from exc

from ._vectorized import (
    UNIX_EPOCH_ORDINAL,
    bs_values_to_ordinals,
    format_bs_iso_list,
    ordinals_to_bs_arrays,
)


def ad_to_bs_series(
    series: pl.Series,
    *,
    output: Literal["iso", "struct"] = "iso",
    errors: Literal["raise", "coerce"] = "raise",
) -> pl.Series:
    """Convert a Polars Date/Datetime Series into BS ISO strings or a (year, month, day) Struct."""
    if output not in ("iso", "struct"):
        raise ValueError(f"output must be 'iso' or 'struct', got {output!r}")

    date_series = series.cast(pl.Date, strict=(errors == "raise"))
    null_mask = date_series.is_null().to_numpy()
    valid_mask = ~null_mask

    phys = date_series.to_physical().to_numpy()
    ordinals = np.zeros(len(date_series), dtype=np.int64)
    if bool(valid_mask.any()):
        ordinals[valid_mask] = phys[valid_mask].astype(np.int64) + UNIX_EPOCH_ORDINAL

    years, months, days, out_mask = ordinals_to_bs_arrays(
        ordinals,
        valid_mask,
        errors=errors,
    )

    if output == "iso":
        formatted = format_bs_iso_list(years, months, days, out_mask)
        return pl.Series(name=series.name, values=formatted, dtype=pl.String)

    df = pl.DataFrame(
        {
            "mask": pl.Series(out_mask, dtype=pl.Boolean),
            "year": pl.Series(years, dtype=pl.Int32),
            "month": pl.Series(months, dtype=pl.Int8),
            "day": pl.Series(days, dtype=pl.Int8),
        }
    ).select(
        pl.when(pl.col("mask")).then(pl.col("year")).otherwise(None).alias("year"),
        pl.when(pl.col("mask")).then(pl.col("month")).otherwise(None).alias("month"),
        pl.when(pl.col("mask")).then(pl.col("day")).otherwise(None).alias("day"),
    )
    return df.to_struct(series.name or "bs_date")


def bs_to_ad_series(
    series: pl.Series,
    *,
    errors: Literal["raise", "coerce"] = "raise",
) -> pl.Series:
    """Convert a Polars Series of BS ISO strings into a Gregorian pl.Date Series."""
    ordinals, valid_mask = bs_values_to_ordinals(series.to_list(), errors=errors)
    out_values: list[int | None] = [
        int(ord_val - UNIX_EPOCH_ORDINAL) if ok else None
        for ord_val, ok in zip(ordinals.tolist(), valid_mask.tolist())
    ]
    return pl.Series(name=series.name, values=out_values, dtype=pl.Int32).cast(pl.Date)


__all__ = ("ad_to_bs_series", "bs_to_ad_series")
