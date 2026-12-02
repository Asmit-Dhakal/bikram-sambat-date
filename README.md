# bikram-sambat-date

A zero-dependency Python library (`bikram-sambat-date`, imported as `bikram_sambat_date`, BS `1970`–`2100`) for Bikram Sambat dates, datetimes, Nepal Standard Time (`UTC+05:45`), `strftime`/`strptime` (English and Devanagari), and calendar rendering, with a `nepali-datetime` / stdlib `datetime`-compatible API.

### Install & Develop with `uv` (recommended)

```bash
uv sync
uv run pytest -v
uv build
```

Or with `pip`:

```bash
pip install -e .
pytest -v
```

### Usage

```python
import datetime as dt
import bikram_sambat_date

# Current BS date & datetime in Nepal Time (UTC+05:45)
today_bs = bikram_sambat_date.date.today()
now_bs = bikram_sambat_date.datetime.now()

# Construct & convert BS <-> AD
d = bikram_sambat_date.date(2083, 8, 17)
ad_date = d.to_datetime_date()                     # datetime.date(2026, 12, 2)
bs_date = bikram_sambat_date.date.from_datetime_date(ad_date)

# Formatting (standard + %K, %k, %n, %N, %D, %G Nepali directives) and parsing
print(now_bs.strftime("%K-%n-%D (%N %G)"))
parsed = bikram_sambat_date.datetime.strptime("2083-08-17 14:05", "%Y-%m-%d %H:%M")

# Timedelta arithmetic & text calendar
next_week = d + bikram_sambat_date.timedelta(days=7)
print(d.calendar())
```

## License

MIT — see [LICENSE.md](LICENSE.md).
