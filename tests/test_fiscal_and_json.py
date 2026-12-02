"""Tests for Nepali fiscal year and JSON serialization helpers."""

from __future__ import annotations

import datetime as dt
import json

import pytest

import bikram_sambat_date as bs
from bikram_sambat_date import (
    NPT,
    BSJSONEncoder,
    date,
    datetime,
    fiscal_quarter,
    fiscal_year,
    fiscal_year_range,
    format_fiscal_year,
    json_default,
)


def test_fiscal_year_and_quarter_boundaries() -> None:
    # Ashad end -> previous fiscal year, Q4
    ashad_end = date(2083, 3, bs.get_bs_month_days(2083, 3))
    assert ashad_end.fiscal_year() == (2082, 2083)
    assert fiscal_year(ashad_end) == (2082, 2083)
    assert ashad_end.fiscal_quarter() == 4
    assert fiscal_quarter(ashad_end) == 4

    # Shrawan 1 -> new fiscal year, Q1
    shrawan_1 = date(2083, 4, 1)
    assert shrawan_1.fiscal_year() == (2083, 2084)
    assert fiscal_year(shrawan_1) == (2083, 2084)
    assert shrawan_1.fiscal_quarter() == 1

    expected_quarters = {
        4: 1, 5: 1, 6: 1,
        7: 2, 8: 2, 9: 2,
        10: 3, 11: 3, 12: 3,
        1: 4, 2: 4, 3: 4,
    }
    for month, expected_q in expected_quarters.items():
        assert date(2083, month, 1).fiscal_quarter() == expected_q

    # datetime inherits date fiscal methods
    dt_obj = datetime(2083, 8, 17, 14, 0, tzinfo=NPT)
    assert dt_obj.fiscal_year() == (2083, 2084)
    assert dt_obj.fiscal_quarter() == 2


def test_fiscal_year_range_and_formatting() -> None:
    start, end = fiscal_year_range(2083)
    assert start == date(2083, 4, 1)
    assert end == date(2084, 3, bs.get_bs_month_days(2084, 3))

    assert format_fiscal_year(date(2083, 8, 17)) == "2083/84"
    assert format_fiscal_year((2083, 2084), short=False) == "2083/2084"
    assert format_fiscal_year((2083, 2084), sep="-", nepali=True) == "२०८३-८४"

    with pytest.raises(ValueError):
        fiscal_year_range(2100)
    with pytest.raises(ValueError):
        fiscal_year_range(1969)
    with pytest.raises(TypeError):
        fiscal_year_range(True)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        format_fiscal_year((2083, 2085))
    with pytest.raises(TypeError):
        fiscal_year(dt.date(2026, 12, 2))  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        format_fiscal_year("2083/84")  # type: ignore[arg-type]


def test_json_serialization_helpers() -> None:
    d = date(2083, 8, 17)
    dt_naive = datetime(2083, 8, 17, 14, 5, 9)
    dt_aware = datetime(2083, 8, 17, 14, 5, 9, tzinfo=NPT)

    payload = {"date": d, "naive": dt_naive, "aware": dt_aware, "items": [d]}
    expected = {
        "date": "2083-08-17",
        "naive": "2083-08-17T14:05:09",
        "aware": "2083-08-17T14:05:09+05:45",
        "items": ["2083-08-17"],
    }

    assert json.loads(json.dumps(payload, default=json_default)) == expected
    assert json.loads(json.dumps(payload, cls=BSJSONEncoder)) == expected

    with pytest.raises(TypeError, match="not JSON serializable"):
        json.dumps({"bad": object()}, default=json_default)
    with pytest.raises(TypeError, match="not JSON serializable"):
        json.dumps({"bad": object()}, cls=BSJSONEncoder)
