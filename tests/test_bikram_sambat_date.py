"""Tests verifying bikram-sambat-date BS/AD conversion, nepali-datetime API parity, and edge cases."""

from __future__ import annotations

import datetime as dt
import pickle
import re
from pathlib import Path

import pytest

import bikram_sambat_date
from bikram_sambat_date import (
    MAXYEAR,
    MINYEAR,
    NPT,
    UTC0545,
    calendar,
    convert_ad_to_bs,
    convert_bs_to_ad,
    date,
    datetime,
    from_devanagari_digits,
    get_bs_month_days,
    get_bs_year_days,
    timedelta,
    to_devanagari_digits,
)


def test_full_range_bijective_roundtrip() -> None:
    """Every single BS date in 1970..2100 must round-trip cleanly with AD."""
    total_days = 0
    expected_ordinal = dt.date(1913, 4, 13).toordinal()

    for year in range(MINYEAR, MAXYEAR + 1):
        for month in range(1, 13):
            dim = get_bs_month_days(year, month)
            assert dim in (29, 30, 31, 32)
            for day in range(1, dim + 1):
                bs = date(year, month, day)
                ad = bs.to_datetime_date()
                assert ad.toordinal() == expected_ordinal
                assert date.from_datetime_date(ad) == bs
                assert convert_bs_to_ad(year, month, day) == ad
                assert convert_ad_to_bs(ad.year, ad.month, ad.day) == (year, month, day)
                expected_ordinal += 1
                total_days += 1

    assert total_days == sum(get_bs_year_days(y) for y in range(MINYEAR, MAXYEAR + 1))
    assert date.min == date(1970, 1, 1)
    assert date.min.to_datetime_date() == dt.date(1913, 4, 13)
    assert date.max.to_datetime_date() == bikram_sambat_date.MAX_AD_DATE


def test_known_reference_dates() -> None:
    """Verify conversion against known BS <-> AD reference dates."""
    expected_pairs = (
        ((1970, 1, 1), dt.date(1913, 4, 13)),
        ((1999, 7, 25), dt.date(1942, 11, 10)),
        ((2050, 1, 1), dt.date(1993, 4, 13)),
        ((2077, 5, 19), dt.date(2020, 9, 4)),
        ((2080, 4, 15), dt.date(2023, 7, 31)),
        ((2083, 8, 17), dt.date(2026, 12, 2)),
        ((2085, 5, 30), dt.date(2028, 9, 15)),
        ((2085, 6, 1), dt.date(2028, 9, 16)),
        ((2087, 12, 16), dt.date(2031, 3, 31)),
    )
    for (y, m, d), ad in expected_pairs:
        assert convert_bs_to_ad(y, m, d) == ad
        assert date.from_datetime_date(ad) == date(y, m, d)

    # 2085-5 and 2088-5 have 30 days in the calendar table
    assert get_bs_month_days(2085, 5) == 30
    assert get_bs_month_days(2088, 5) == 30


def test_validation_and_bounds() -> None:
    with pytest.raises(TypeError):
        date(True, 1, 1)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        date("2083", 1, 1)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        date(1969, 12, 30)
    with pytest.raises(ValueError):
        date(2101, 1, 1)
    with pytest.raises(ValueError):
        date(2083, 13, 1)
    with pytest.raises(ValueError):
        date(2083, 1, 32)
    with pytest.raises(ValueError):
        date.from_datetime_date(dt.date(1913, 4, 12))
    with pytest.raises(ValueError):
        datetime(2083, 8, 17, 24, 0, 0)
    with pytest.raises(ValueError):
        datetime(2083, 8, 17, 12, 60, 0)


def test_date_arithmetic_and_comparisons() -> None:
    d1 = date(2083, 8, 17)
    d2 = d1 + timedelta(days=30)
    assert d2 - d1 == timedelta(days=30)
    assert d2 - timedelta(days=30) == d1
    assert d1 < d2
    assert d1 <= date(2083, 8, 17)
    assert d2 > d1
    assert d2 >= date(2083, 9, 17)
    assert d1.weekday() == d1.to_datetime_date().weekday()
    assert d1.isoweekday() == d1.to_datetime_date().isoweekday()

    # Match stdlib datetime: date != datetime and date < datetime raises TypeError
    dt1 = datetime(2083, 8, 17, 0, 0, 0)
    assert isinstance(dt1, date)
    assert (d1 == dt1) is False
    assert (d1 != dt1) is True
    with pytest.raises(TypeError):
        _ = d1 < dt1


def test_datetime_arithmetic_and_timezone() -> None:
    dt_naive = datetime(2083, 8, 17, 23, 30, 0)
    dt_next = dt_naive + timedelta(hours=1, minutes=15)
    assert dt_next == datetime(2083, 8, 18, 0, 45, 0)
    assert dt_next - dt_naive == timedelta(hours=1, minutes=15)

    dt_npt = datetime(2083, 8, 17, 14, 0, 0, tzinfo=UTC0545())
    assert dt_npt.utcoffset() == timedelta(hours=5, minutes=45)
    assert dt_npt.tzname() == "UTC+05:45"
    dt_utc = dt_npt.astimezone(dt.timezone.utc)
    assert dt_utc.hour == 8 and dt_utc.minute == 15
    assert dt_utc.astimezone(NPT) == dt_npt

    now_npt = datetime.now()
    assert now_npt.tzinfo is None
    now_aware = datetime.now(NPT)
    assert now_aware.tzinfo == NPT
    assert date.today() == now_npt.date()


def test_strftime_and_strptime() -> None:
    d = datetime(2083, 8, 17, 14, 5, 9, 123000, tzinfo=NPT)
    assert d.strftime("%Y-%m-%d %H:%M:%S") == "2083-08-17 14:05:09"
    assert d.strftime("%K-%n-%D (%k %N %G)") == "२०८३-०८-१७ (८३ मंसिर बुधबार)"
    assert d.strftime("%d %B %Y %I:%M %p %z %Z") == "17 Mangsir 2083 02:05 PM +0545 UTC+05:45"
    assert d.strftime("100%% %Y") == "100% 2083"

    parsed = datetime.strptime("2083-08-17 14:05:09.123000 +0545", "%Y-%m-%d %H:%M:%S.%f %z")
    assert parsed == d
    assert parsed.utcoffset() == timedelta(hours=5, minutes=45)

    parsed_np = datetime.strptime("२०८३-०८-१७ मंसिर बुधबार 02:05 PM", "%K-%n-%D %N %G %I:%M %p")
    assert parsed_np == datetime(2083, 8, 17, 14, 5)

    parsed_np_alt = datetime.strptime("२०८३-०८-१७ मंसिर बुधवार", "%K-%n-%D %N %G")
    assert parsed_np_alt == datetime(2083, 8, 17)

    parsed_html_spelling = datetime.strptime("2083 असार 15", "%Y %N %d")
    assert parsed_html_spelling == datetime(2083, 3, 15)

    parsed_yday = datetime.strptime("2083-001", "%Y-%j")
    assert parsed_yday == datetime(2083, 1, 1)


def test_combine_replace_timetuple_and_timestamp() -> None:
    d = date(2083, 8, 17)
    t = dt.time(14, 0, 12, tzinfo=NPT)
    combined = datetime.combine(d, t)
    assert combined == datetime(2083, 8, 17, 14, 0, 12, tzinfo=NPT)
    assert combined.replace(day=18, hour=9) == datetime(2083, 8, 18, 9, 0, 12, tzinfo=NPT)

    ts = combined.timestamp()
    assert datetime.fromtimestamp(ts, tz=NPT) == combined
    assert datetime.fromtimestamp(ts) == combined.replace(tzinfo=None)

    tt = d.timetuple()
    assert (tt.tm_year, tt.tm_mon, tt.tm_mday, tt.tm_wday) == (2083, 8, 17, d.weekday())
    assert calendar.monthrange(2078, 1) == (date(2078, 1, 1).weekday(), 31)


def test_isoformat_and_calendar() -> None:
    d = date(2083, 8, 17)
    assert d.isoformat() == "2083-08-17"
    assert date.fromisoformat("2083-08-17") == d
    assert date.fromisoformat("20830817") == d

    dt_obj = datetime(2083, 8, 17, 14, 0, 12, tzinfo=NPT)
    iso = dt_obj.isoformat()
    assert iso == "2083-08-17T14:00:12+05:45"
    assert datetime.fromisoformat(iso) == dt_obj
    assert datetime.fromisoformat("2083-08-17T08:15:00Z").astimezone(NPT) == datetime(
        2083, 8, 17, 14, 0, 0, tzinfo=NPT
    )

    cal_en = date(2078, 1, 1).calendar()
    assert "Baishakh 2078" in cal_en
    assert "Sun Mon Tue Wed Thu Fri Sat" in cal_en
    assert cal_en == calendar.month(2078, 1)

    cal_np = calendar.month(2083, 8, nepali=True)
    assert "मंसिर २०८३" in cal_np
    assert "आईत सोम मंगल बुध बिही शुक्र शनि" in cal_np

    year_cal = calendar.calendar(2083)
    assert "2083" in year_cal
    assert "Baishakh 2083" in year_cal
    assert "Chaitra 2083" in year_cal


def test_digit_helpers() -> None:
    assert to_devanagari_digits(2083) == "२०८३"
    assert to_devanagari_digits("2083-08-17") == "२०८३-०८-१७"
    assert from_devanagari_digits("२०८३-०८-१७") == "2083-08-17"


def test_edge_cases_and_regressions() -> None:
    # Version matches pyproject.toml
    pyproject_text = (Path(__file__).resolve().parents[1] / "pyproject.toml").read_text(encoding="utf-8")
    match = re.search(r'^version\s*=\s*"([^"]+)"', pyproject_text, re.MULTILINE)
    assert match is not None
    assert bikram_sambat_date.__version__ == match.group(1)

    # fromisoformat rejects signs and non-ASCII digits
    for bad_iso in ("2083-+8-+7", "2083- 8- 7", "२०८३०८१७", "2083-8-7"):
        with pytest.raises(ValueError):
            date.fromisoformat(bad_iso)

    # strptime %z handles lowercase 'z', %Z handles UTC/NPT/UTC+05:45, and %- directives work
    assert datetime.strptime("2083-08-17 z", "%Y-%m-%d %z").tzinfo == dt.timezone.utc
    assert datetime.strptime("2083-08-17 UTC", "%Y-%m-%d %Z").tzinfo == dt.timezone.utc
    assert datetime.strptime("2083-08-17 UTC+05:45", "%Y-%m-%d %Z").tzinfo == NPT
    assert datetime.strptime("2083-08-17 NPT", "%Y-%m-%d %Z").tzinfo == NPT
    assert datetime.strptime("2083-8-7 5:9", "%Y-%-m-%-d %-H:%-M") == datetime(2083, 8, 7, 5, 9)

    # from_ad on datetime accepts both datetime.date and datetime.datetime
    assert datetime.from_ad(dt.date(2026, 12, 2)) == datetime(2083, 8, 17, 0, 0)
    assert datetime.from_ad(dt.datetime(2026, 12, 2, 10, 30)) == datetime(2083, 8, 17, 10, 30)

    # Mixed naive vs aware comparisons raise TypeError
    naive = datetime(2083, 8, 17, 12, 0)
    aware = datetime(2083, 8, 17, 12, 0, tzinfo=NPT)
    assert (naive == aware) is False
    with pytest.raises(TypeError):
        _ = naive < aware

    # utcnow, utcfromtimestamp, ctime, __format__, and pickle
    assert datetime.utcnow().tzinfo is None
    assert datetime.utcfromtimestamp(0) == datetime(2026, 9, 17)
    assert date(2083, 8, 17).ctime() == "Wed Man 17 00:00:00 2083"
    assert f"{date(2083, 8, 17):%K-%n-%D}" == "२०८३-०८-१७"
    assert pickle.loads(pickle.dumps(aware)) == aware
    assert pickle.loads(pickle.dumps(date(2083, 8, 17))) == date(2083, 8, 17)

    # Nepali yearly calendar header aligns columns consistently
    year_cal_np = calendar.calendar(2083, nepali=True)
    assert "२०८३" in year_cal_np
    assert "बैशाख २०८३" in year_cal_np
    header_line = next(line for line in year_cal_np.splitlines() if "आईत" in line)
    assert header_line.index("आईत", 1) == len("आईत सोम मंगल बुध बिही शुक्र शनि") + 4
