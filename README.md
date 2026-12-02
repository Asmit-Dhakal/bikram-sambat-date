# bikram-sambat-date

A zero-dependency, typed Python library for **Bikram Sambat (B.S.)** dates, datetimes, Nepal Standard Time (`UTC+05:45`), localized formatting and parsing (`strftime` / `strptime`), and text calendars—with an API compatible with `nepali-datetime` and Python's standard `datetime` module.

## Overview

`bikram-sambat-date` provides drop-in `date`, `datetime`, `NPT` (`UTC0545`), and `calendar` primitives for working with the Nepali Bikram Sambat calendar across **BS `1970-01-01` – `2100-12-31`** (`1913-04-13` – `2044-04-13` A.D.).

### Why `bikram-sambat-date`?

- **Bijective BS ↔ AD Conversion:** Precomputed cumulative ordinals guarantee every date in `1970–2100 BS` round-trips cleanly without drift.
- **Stdlib-Familiar API:** Mirrors Python's `datetime.date`, `datetime.datetime`, and `calendar` interfaces (`isoformat`, `fromisoformat`, `replace`, `combine`, `timetuple`, `astimezone`, `timedelta` arithmetic, comparisons, and `pickle`).
- **`nepali-datetime` Compatibility:** Supports `from_datetime_date`, `to_datetime_date`, `NPT`, and Nepali directives (`%K`, `%k`, `%n`, `%N`, `%D`, `%G`).
- **Zero Runtime Dependencies:** Uses only the Python standard library.
- **Fully Typed (`py.typed`):** Includes complete inline type annotations (PEP 561) verified with `mypy`.

## Features

### Core Functionality

- **BS ↔ AD Conversion:**
  - Object-oriented via `date` / `datetime` (`to_datetime_date()`, `to_datetime_datetime()`, `to_ad()`, `from_datetime_date()`, `from_datetime_datetime()`, `from_ad()`)
  - Functional helpers (`convert_bs_to_ad()`, `convert_ad_to_bs()`, `get_bs_month_days()`, `get_bs_year_days()`)
- **Nepal Standard Time (`UTC+05:45`):**
  - `UTC0545` `tzinfo` subclass and ready-to-use `NPT` singleton
  - `date.today()`, `datetime.now()`, `datetime.fromtimestamp()`, and `timestamp()` default to Nepal Time
- **Localized Formatting & Parsing (`strftime` / `strptime`):**
  - Standard Python directives (`%Y`, `%y`, `%m`, `%d`, `%B`, `%b`, `%A`, `%a`, `%w`, `%j`, `%H`, `%I`, `%p`, `%M`, `%S`, `%f`, `%z`, `%Z`, `%%`)
  - Unpadded directives (`%-m`, `%-d`, `%-j`, `%-H`, `%-I`, `%-M`, `%-S`, `%-n`, `%-D`)
  - Nepali Unicode directives (`%K`, `%k`, `%n`, `%N`, `%D`, `%G`) with alternate Nepali & English month/weekday spelling aliases when parsing
- **Text Calendars (`bikram_sambat_date.calendar`):**
  - Sunday-first monthly and multi-column yearly calendars in both English and Devanagari (`nepali=True`)
  - `month()`, `calendar()`, `monthrange()`, `prmonth()`, `prcal()`, plus `date.calendar()`
- **Devanagari Digit Helpers:**
  - `to_devanagari_digits()` and `from_devanagari_digits()`

### Supported Bounds & Validation

- **BS Range:** `1970-01-01` (`MINYEAR = 1970`) to `2100-12-31` (`MAXYEAR = 2100`)
- **AD Range:** `1913-04-13` (`MIN_AD_DATE_EQ_BS_DATE`) to `2044-04-13` (`MAX_AD_DATE`)
- Strict integer and range checks (`bool` rejected; invalid months, days, times, or out-of-range ordinals raise `TypeError` / `ValueError`)

## Requirements

- Python `3.9+` (tested on `3.9` – `3.14`)
- No third-party runtime dependencies

## Installation

### Via `pip`

```bash
pip install bikram-sambat-date

# Optional integrations (core remains zero-dependency)
pip install "bikram-sambat-date[pydantic]"
pip install "bikram-sambat-date[sqlalchemy]"
pip install "bikram-sambat-date[django]"
pip install "bikram-sambat-date[drf]"
pip install "bikram-sambat-date[pandas]"
pip install "bikram-sambat-date[polars]"
```

### Via `uv`

```bash
uv add bikram-sambat-date
```

### From source

```bash
git clone https://github.com/Asmit-Dhakal/bikram-sambat-date.git
cd bikram-sambat-date
pip install -e .
```

## Quick Start

```python
import bikram_sambat_date as bs

# 1. Current BS date & datetime in Nepal Standard Time (UTC+05:45)
today_bs = bs.date.today()
now_bs = bs.datetime.now()                 # naive datetime in Nepal Time
now_aware = bs.datetime.now(bs.NPT)        # timezone-aware (UTC+05:45)

# 2. Construct & convert BS <-> AD
d = bs.date(2083, 8, 17)
ad_date = d.to_datetime_date()             # datetime.date(2026, 12, 2)
bs_date = bs.date.from_datetime_date(ad_date)

# 3. Direct functional helpers
ad_date = bs.convert_bs_to_ad(2083, 8, 17)
bs_tuple = bs.convert_ad_to_bs(2026, 12, 2)  # (2083, 8, 17)

# 4. Timedelta arithmetic & comparisons
next_week = d + bs.timedelta(days=7)
diff = next_week - d                       # datetime.timedelta(days=7)

# 5. Formatting & parsing (standard + Nepali Unicode directives)
print(now_bs.strftime("%K-%n-%D (%k %N %G)"))
parsed = bs.datetime.strptime("२०८३-०८-१७ मंसिर", "%K-%n-%D %N")

# 6. Monthly & yearly text calendars
print(d.calendar())
print(bs.calendar.month(2083, 8, nepali=True))
```

## Usage Guide

### Creating & Converting Dates

```python
import datetime as dt
import bikram_sambat_date as bs

# From BS year, month, day
d = bs.date(2083, 8, 17)
dt_obj = bs.datetime(2083, 8, 17, 14, 30, 0, tzinfo=bs.NPT)

# From Gregorian datetime.date / datetime.datetime
d_from_ad = bs.date.from_ad(dt.date(2026, 12, 2))
dt_from_ad = bs.datetime.from_ad(dt.datetime(2026, 12, 2, 14, 30))

# To Gregorian datetime.date / datetime.datetime
ad_d = d.to_ad()                           # datetime.date(2026, 12, 2)
ad_dt = dt_obj.to_ad()                     # datetime.datetime(2026, 12, 2, 14, 30, tzinfo=NPT)

# ISO 8601 strings
assert bs.date.fromisoformat("2083-08-17") == d
assert bs.date.fromisoformat("20830817") == d
assert bs.datetime.fromisoformat("2083-08-17T14:30:00+05:45") == dt_obj
```

### Timezones & Nepal Standard Time (`NPT`)

`datetime.now()` and `datetime.fromtimestamp(ts)` return naive BS datetimes localized to Nepal Standard Time (`UTC+05:45`). Pass `tz=bs.NPT` (or any `datetime.tzinfo`) for timezone-aware instances:

```python
import datetime as dt
import bikram_sambat_date as bs

aware_npt = bs.datetime(2083, 8, 17, 14, 0, tzinfo=bs.NPT)
aware_utc = aware_npt.astimezone(dt.timezone.utc)  # 2083-08-17 08:15:00+00:00

# Naive datetimes treat Nepal Time as their implicit local zone in timestamp() / astimezone()
naive_npt = bs.datetime(2083, 8, 17, 14, 0)
assert naive_npt.timestamp() == aware_npt.timestamp()
```

### Formatting & Parsing (`strftime` / `strptime`)

```python
import bikram_sambat_date as bs

dt_obj = bs.datetime(2083, 8, 17, 14, 5, 9, tzinfo=bs.NPT)

print(dt_obj.strftime("%Y-%m-%d %H:%M:%S %Z"))   # 2083-08-17 14:05:09 UTC+05:45
print(dt_obj.strftime("%K-%n-%D %N %G"))         # २०८३-०८-१७ मंसिर बुधबार
print(dt_obj.strftime("%-m/%-d/%y %-I:%M %p"))   # 8/17/83 2:05 PM

# Parsing recognizes ASCII or Devanagari digits and common Nepali month/weekday aliases
p1 = bs.datetime.strptime("२०८३-०८-१७ मंसिर बुधबार 02:05 PM", "%K-%n-%D %N %G %I:%M %p")
p2 = bs.datetime.strptime("2083 असार 15 UTC+05:45", "%Y %N %d %Z")
```

### Calendars & Month Length Helpers

```python
import bikram_sambat_date as bs

# Query month/year lengths
days_in_month = bs.get_bs_month_days(2083, 8)    # 30
days_in_year = bs.get_bs_year_days(2083)         # 365
first_weekday, num_days = bs.calendar.monthrange(2083, 8)

# Render or print monthly / yearly calendars
print(bs.calendar.month(2083, 8))                # English month grid
print(bs.calendar.month(2083, 8, nepali=True))   # Nepali Unicode month grid
print(bs.calendar.calendar(2083, cols=3))        # Full-year calendar (3 columns)
bs.calendar.prmonth(2083, 8, nepali=True)
```

### Devanagari Digit Utilities

```python
import bikram_sambat_date as bs

assert bs.to_devanagari_digits(2083) == "२०८३"
assert bs.to_devanagari_digits("2083-08-17") == "२०८३-०८-१७"
assert bs.from_devanagari_digits("२०८३-०८-१७") == "2083-08-17"
```

### Nepali Fiscal Year & JSON Serialization

```python
import json
import bikram_sambat_date as bs

d = bs.date(2083, 8, 17)
assert d.fiscal_year() == (2083, 2084)
assert d.fiscal_quarter() == 2
assert bs.format_fiscal_year(d) == "2083/84"
assert bs.format_fiscal_year(d, nepali=True) == "२०८३/८४"

fy_start, fy_end = bs.fiscal_year_range(2083)

payload = {"date": d, "fy_start": fy_start, "fy_end": fy_end}
print(json.dumps(payload, default=bs.json_default))
print(json.dumps(payload, cls=bs.BSJSONEncoder))
```

### Optional Framework & Data Integrations

All integrations keep the core package zero-dependency and live under `bikram_sambat_date.integrations`:

- **Pydantic v2 (`[pydantic]`):** `BSDate`, `BSDatetime`, and `BSDateFromAD` in `bikram_sambat_date.integrations.pydantic` (for FastAPI / Litestar models and OpenAPI schemas).
- **SQLAlchemy 2.0 (`[sqlalchemy]`):** `BSDateType` and `BSDatetimeType` `TypeDecorator`s in `bikram_sambat_date.integrations.sqlalchemy` (stores Gregorian `DATE`/`DATETIME`, exposes `bs.date`/`bs.datetime` in Python).
- **Django & DRF (`[django]`, `[drf]`):** `BSDateField`, `BSDateTimeField`, `BSDateFormField`, `BSDateTimeFormField` in `bikram_sambat_date.integrations.django`, and DRF serializer fields in `bikram_sambat_date.integrations.drf`. *(Note: ORM SQL date-part lookups like `__year`/`__month` are explicitly blocked so queries don't silently filter on Gregorian months; use `__range` instead.)*
- **pandas & Polars (`[pandas]`, `[polars]`):** NumPy-vectorized `ad_to_bs_series()` and `bs_to_ad_series()` in `bikram_sambat_date.integrations.pandas` and `bikram_sambat_date.integrations.polars`.

```python
import datetime as dt
import bikram_sambat_date as bs
from pydantic import BaseModel
from bikram_sambat_date.integrations.pydantic import BSDate, BSDatetime

class Event(BaseModel):
    bs_on: BSDate
    created_at: BSDatetime

ev = Event(bs_on="2083-08-17", created_at="2083-08-17T14:30:00+05:45")
assert ev.bs_on == bs.date(2083, 8, 17)
print(ev.model_dump_json())
```

## Nepali `strftime` / `strptime` Directives

In addition to standard Python `datetime` directives (`%Y`, `%y`, `%m`, `%d`, `%B`, `%b`, `%A`, `%a`, `%w`, `%j`, `%H`, `%I`, `%p`, `%M`, `%S`, `%f`, `%z`, `%Z`, `%%`, plus `%-m`, `%-d`, `%-j`, `%-H`, `%-I`, `%-M`, `%-S` for unpadded values, and `%U`, `%W`, `%c`, `%x`, `%X` in `strftime`), the following Nepali directives are supported:

| Code | Meaning | Example |
| --- | --- | --- |
| `%K` | 4-digit BS year (Devanagari) | `२०८३` |
| `%k` | 2-digit BS year (Devanagari) | `८३` |
| `%n` / `%-n` | 2-digit / unpadded BS month (Devanagari) | `०८` / `८` |
| `%N` | BS month name (Devanagari) | `मंसिर` |
| `%D` / `%-D` | 2-digit / unpadded BS day (Devanagari) | `१७` / `१७` |
| `%G` | Weekday name (Devanagari) | `बुधबार` |

> **Note:** When parsing 2-digit years (`%y` or `%k`) with `strptime`, years map to `2000 + yy`. Use `%Y` or `%K` for `1970–1999 BS`.

## API Reference

| Export | Description |
| --- | --- |
| `date`, `datetime` | BS `date` and `datetime` classes mirroring Python's `datetime` |
| `UTC0545`, `NPT`, `NEPAL_TIME_UTC_OFFSET` | Nepal Standard Time (`UTC+05:45`) `tzinfo` and offset |
| `time`, `timedelta`, `timezone`, `tzinfo` | Re-exported standard library `datetime` types |
| `convert_bs_to_ad`, `convert_ad_to_bs` | Functional BS ↔ AD date conversion helpers |
| `get_bs_month_days`, `get_bs_year_days` | Month and year length lookups for `1970–2100 BS` |
| `to_devanagari_digits`, `from_devanagari_digits` | ASCII ↔ Devanagari digit conversion |
| `fiscal_year`, `fiscal_quarter`, `fiscal_year_range`, `format_fiscal_year` | Nepali fiscal year (Shrawan 1 – Ashad end) helpers |
| `json_default`, `BSJSONEncoder` | `json.dumps` / `orjson` serialization helpers for `date` and `datetime` |
| `calendar` | Submodule with `month`, `calendar`, `monthrange`, `prmonth`, `prcal` |
| `MINYEAR`, `MAXYEAR`, `MIN_AD_DATE_EQ_BS_DATE`, `MAX_AD_DATE` | Supported BS (`1970..2100`) and AD (`1913-04-13..2044-04-13`) bounds |
| `BS_MONTH_DAYS`, `BS_MONTHS_EN`, `BS_MONTHS_EN_ABBR`, `BS_MONTHS_NP` | Calendar month tables and localized names |
| `WEEKDAYS_EN`, `WEEKDAYS_EN_ABBR`, `WEEKDAYS_NP`, `BS_DAYS_*`, `NEPALI_DIGITS` | Weekday tuples and Devanagari numeral tuple |

## Development

```bash
uv sync
uv run pytest -v
uvx ruff check .
uvx mypy bikram_sambat_date
uv build
```

## Changelog

See [CHANGELOG.md](https://github.com/Asmit-Dhakal/bikram-sambat-date/blob/main/CHANGELOG.md) for release notes.

## License

MIT License — see [LICENSE.md](https://github.com/Asmit-Dhakal/bikram-sambat-date/blob/main/LICENSE.md).
