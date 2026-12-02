# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.0] - 2026-12-02

### Added
- **Nepali Fiscal Year Helpers:** `fiscal_year()`, `fiscal_quarter()`, `fiscal_year_range()`, and `format_fiscal_year()`, plus `date.fiscal_year()` and `date.fiscal_quarter()` methods.
- **JSON Serialization Helpers:** `json_default()` and `BSJSONEncoder` for `json.dumps()` and `orjson.dumps()`.
- **Optional Pydantic v2 Integration (`[pydantic]`):** `BSDate`, `BSDatetime`, and `BSDateFromAD` in `bikram_sambat_date.integrations.pydantic` with OpenAPI JSON Schema support.
- **Optional SQLAlchemy 2.0 Integration (`[sqlalchemy]`):** `BSDateType` and `BSDatetimeType` `TypeDecorator`s in `bikram_sambat_date.integrations.sqlalchemy`.
- **Optional Django & DRF Integrations (`[django]`, `[drf]`):** `BSDateField`, `BSDateTimeField`, `BSDateFormField`, and `BSDateTimeFormField` in `bikram_sambat_date.integrations.django` (with `USE_TZ`, `deconstruct()`, and Gregorian date-part lookup/transform guards), plus DRF serializer fields in `bikram_sambat_date.integrations.drf`.
- **Optional pandas & Polars Integrations (`[pandas]`, `[polars]`):** NumPy `searchsorted`-vectorized `ad_to_bs_series()` and `bs_to_ad_series()` converters in `bikram_sambat_date.integrations.pandas` and `bikram_sambat_date.integrations.polars`.

### Changed
- Precomputed `MONTH_START_OFFSETS` in `bikram_sambat_date/_data.py` so `bs_day_of_year()` and `bs_to_ordinal()` run in `O(1)` without summing month slices.

## [0.1.1] - 2026-12-02

### Fixed
- `datetime.from_ad()` now accepts `datetime.date` as well as `datetime.datetime`, fixing a `mypy` Liskov substitution error against `date.from_ad()`.
- `date.fromisoformat()` and `datetime.fromisoformat()` now require strict ASCII digits, rejecting signs (`2083-+8-+7`) and non-ASCII digits.
- `datetime.strptime()` now handles lowercase `'z'` in `%z` without raising `ValueError`, parses `%Z` timezone names (`UTC`, `GMT`, `NPT`, and `UTC±HH:MM` offsets such as `UTC+05:45`), and supports unpadded `%-` directives (`%-m`, `%-d`, `%-j`, `%-H`, `%-I`, `%-M`, `%-S`, `%-n`, `%-D`).
- `calendar.month(..., nepali=True)` and `calendar.calendar(..., nepali=True)` now align Devanagari headings and multi-column layouts using the Nepali header width.

### Changed
- `bikram_sambat_date.__version__` now reads the installed package version dynamically via `importlib.metadata` instead of hardcoding the version string.
- Sorted `__all__` in `bikram_sambat_date/__init__.py`, `__slots__` in `bikram_sambat_date/_datetime.py`, and imports in `calendar.py` and tests.
- Added `ruff`, `mypy`, and built-wheel smoke tests to CI (`.github/workflows/ci.yml`), plus expanded regression tests in `tests/test_bikram_sambat_date.py`.

## [0.1.0] - 2026-12-02

### Added
- Initial release of `bikram-sambat-date` for Bikram Sambat (`1970-01-01` – `2100-12-31` B.S.) date, datetime, `UTC+05:45` (`NPT` / `UTC0545`) timezone, `strftime`/`strptime` with Nepali Unicode directives (`%K`, `%k`, `%n`, `%N`, `%D`, `%G`), and English/Nepali text calendars.
- Zero runtime dependencies, typed public API (`py.typed`), and full `nepali-datetime`-compatible helpers.

[0.2.0]: https://github.com/Asmit-Dhakal/bikram-sambat-date/compare/v0.1.1...v0.2.0
[0.1.1]: https://github.com/Asmit-Dhakal/bikram-sambat-date/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/Asmit-Dhakal/bikram-sambat-date/releases/tag/v0.1.0
