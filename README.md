# bikram-sambat-date

A zero-dependency, typed Python library for **Bikram Sambat (B.S.)** dates, datetimes, Nepal Standard Time (`UTC+05:45`), localized formatting/parsing (`strftime`/`strptime`), and text calendars, with an API compatible with `nepali-datetime` and Python's standard `datetime` module.

- **Supported range:** `1970-01-01` – `2100-12-31` B.S. (`1913-04-13` – `2044-04-13` A.D.)
- **Python compatibility:** `>= 3.9`
- **Dependencies:** None (pure Python standard library)

## Installation

```bash
pip install bikram-sambat-date
```

Or with [`uv`](https://docs.astral.sh/uv/):

```bash
uv add bikram-sambat-date
```

## Quickstart

```python
import bikram_sambat_date as bs

# Current BS date & datetime in Nepal Standard Time (UTC+05:45)
today_bs = bs.date.today()
now_bs = bs.datetime.now()
now_aware = bs.datetime.now(bs.NPT)

# Construct & convert BS <-> AD
d = bs.date(2083, 8, 17)
ad_date = d.to_datetime_date()                     # datetime.date(2026, 12, 2)
bs_date = bs.date.from_datetime_date(ad_date)

# Direct functional helpers
ad_date = bs.convert_bs_to_ad(2083, 8, 17)
bs_tuple = bs.convert_ad_to_bs(2026, 12, 2)        # (2083, 8, 17)

# Timedelta arithmetic & comparisons
next_week = d + bs.timedelta(days=7)
diff = next_week - d                               # datetime.timedelta(days=7)

# Formatting & parsing (standard + Nepali Unicode directives)
print(now_bs.strftime("%K-%n-%D (%k %N %G)"))
parsed = bs.datetime.strptime("२०८३-०८-१७ मंसिर", "%K-%n-%D %N")

# Monthly & yearly text calendars
print(d.calendar())
print(bs.calendar.month(2083, 8, nepali=True))
```

## Nepali `strftime` / `strptime` Directives

In addition to standard Python `datetime` directives (`%Y`, `%y`, `%m`, `%d`, `%B`, `%b`, `%A`, `%a`, `%w`, `%j`, `%U`, `%W`, `%H`, `%I`, `%p`, `%M`, `%S`, `%f`, `%z`, `%Z`, `%%`), the following Nepali directives are supported:

| Code | Meaning | Example |
| --- | --- | --- |
| `%K` | 4-digit BS year (Devanagari) | `२०८३` |
| `%k` | 2-digit BS year (Devanagari) | `८३` |
| `%n` | 2-digit BS month (Devanagari) | `०८` |
| `%N` | BS month name (Devanagari) | `मंसिर` |
| `%D` | 2-digit BS day (Devanagari) | `१७` |
| `%G` | Weekday name (Devanagari) | `बुधबार` |

> Note: When parsing 2-digit years (`%y` or `%k`) with `strptime`, years map to `2000 + yy`. Use `%Y` or `%K` for 1970–1999 BS.

## Development

```bash
uv sync
uv run pytest -v
uv build
```

## License

MIT License — see [LICENSE.md](https://github.com/Asmit-Dhakal/bikram-sambat-date/blob/main/LICENSE.md).
