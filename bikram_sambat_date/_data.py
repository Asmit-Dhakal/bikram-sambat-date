"""Static Bikram Sambat calendar data ported from nepalidate.org."""

from __future__ import annotations

import datetime as _dt

MINYEAR: int = 1970
MAXYEAR: int = 2100

MIN_AD_DATE_EQ_BS_DATE: _dt.date = _dt.date(1913, 4, 13)  # BS 1970-01-01
MIN_AD_ORDINAL: int = MIN_AD_DATE_EQ_BS_DATE.toordinal()

NEPALI_DIGITS: tuple[str, ...] = ("०", "१", "२", "३", "४", "५", "६", "७", "८", "९")

BS_MONTHS_NP: tuple[str, ...] = (
    "बैशाख",
    "जेठ",
    "आषाढ",
    "श्रावण",
    "भदौ",
    "असोज",
    "कार्तिक",
    "मंसिर",
    "पौष",
    "माघ",
    "फाल्गुन",
    "चैत्र",
)

# Alternate Devanagari spellings used in public/index.html and common Nepali text.
BS_MONTHS_NP_ALIASES: dict[str, int] = {
    **{name: idx for idx, name in enumerate(BS_MONTHS_NP, start=1)},
    "वैशाख": 1,
    "असार": 3,
    "साउन": 4,
    "भाद्र": 5,
    "आश्विन": 6,
    "असौज": 6,
    "मङ्सिर": 8,
    "पुष": 9,
    "पुस": 9,
    "फागुन": 11,
    "चैत": 12,
}

BS_MONTHS_EN: tuple[str, ...] = (
    "Baishakh",
    "Jestha",
    "Ashadh",
    "Shrawan",
    "Bhadra",
    "Ashwin",
    "Kartik",
    "Mangsir",
    "Poush",
    "Magh",
    "Falgun",
    "Chaitra",
)

BS_MONTHS_EN_ABBR: tuple[str, ...] = (
    "Bai",
    "Jes",
    "Ash",
    "Shr",
    "Bha",
    "Asw",
    "Kar",
    "Man",
    "Pou",
    "Mag",
    "Fal",
    "Cha",
)

BS_MONTHS_EN_ALIASES: dict[str, int] = {
    **{name.lower(): idx for idx, name in enumerate(BS_MONTHS_EN, start=1)},
    "baisakh": 1,
    "vaisakh": 1,
    "vaishakh": 1,
    "jeth": 2,
    "jesth": 2,
    "ashar": 3,
    "asar": 3,
    "shravan": 4,
    "sawan": 4,
    "saun": 4,
    "bhadau": 5,
    "asoj": 6,
    "aswin": 6,
    "kartick": 7,
    "kattik": 7,
    "margashirsha": 8,
    "paush": 9,
    "push": 9,
    "pus": 9,
    "phalgun": 11,
    "fagun": 11,
    "chait": 12,
}

# Python weekday(): 0 = Monday .. 6 = Sunday.
# Note: public/index.js lists Sunday-first; we provide both Sunday-first constants
# for JS parity and Python weekday-indexed tuples for internal formatting.
BS_DAYS_SUN_FIRST: tuple[str, ...] = ("आईत", "सोम", "मंगल", "बुध", "बिही", "शुक्र", "शनि")
BS_DAYS_FULL_SUN_FIRST: tuple[str, ...] = (
    "आइतवार",
    "सोमवार",
    "मंगलवार",
    "बुधवार",
    "बिहिवार",
    "शुक्रवार",
    "शनिवार",
)
BS_DAYS_NP_SUN_FIRST: tuple[str, ...] = (
    "आइतबार",
    "सोमबार",
    "मंगलबार",
    "बुधबार",
    "बिहिबार",
    "शुक्रबार",
    "शनिबार",
)

AD_DAYS_SUN_FIRST: tuple[str, ...] = ("sun", "mon", "tue", "wed", "thu", "fri", "sat")
AD_DAYS_FULL_SUN_FIRST: tuple[str, ...] = (
    "Sunday",
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
)

# Python weekday()-indexed (0=Monday .. 6=Sunday)
WEEKDAYS_EN: tuple[str, ...] = (
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
)
WEEKDAYS_EN_ABBR: tuple[str, ...] = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
WEEKDAYS_NP: tuple[str, ...] = (
    "सोमबार",
    "मंगलबार",
    "बुधबार",
    "बिहिबार",
    "शुक्रबार",
    "शनिबार",
    "आइतबार",
)
WEEKDAYS_NP_ABBR: tuple[str, ...] = ("सोम", "मंगल", "बुध", "बिही", "शुक्र", "शनि", "आईत")

WEEKDAYS_NP_ALIASES: dict[str, int] = {
    **{name: idx for idx, name in enumerate(WEEKDAYS_NP)},
    **{name: idx for idx, name in enumerate(WEEKDAYS_NP_ABBR)},
    "सोमवार": 0,
    "मंगलवार": 1,
    "बुधवार": 2,
    "बिहिवार": 3,
    "बिहीबार": 3,
    "बिहीवार": 3,
    "शुक्रवार": 4,
    "शनिवार": 5,
    "आइतवार": 6,
    "आईतवार": 6,
    "आईतबार": 6,
    "आइत": 6,
}

BS_MONTH_UPPER_DAYS: tuple[tuple[int, int], ...] = (
    (30, 31),
    (31, 32),
    (31, 32),
    (31, 32),
    (31, 32),
    (30, 31),
    (29, 30),
    (29, 30),
    (29, 30),
    (29, 30),
    (29, 30),
    (30, 31),
)

EXTRACTED_BS_MONTH_DATA: tuple[tuple[int, ...], ...] = (
    (
        0, 1, 1, 22, 1, 3, 1, 1, 1, 3, 1, 22, 1, 3, 1, 3, 1, 22, 1, 3, 1, 19,
        1, 3, 1, 1, 3, 1, 2, 2, 1, 3, 1,
    ),
    (
        1, 2, 2, 2, 2, 2, 2, 1, 3, 1, 3, 1, 2, 2, 2, 3, 2, 2, 2, 1, 3, 1, 3, 1,
        2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 3, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2,
        2, 1, 3, 1, 2, 2, 2, 2, 2, 1, 1, 1, 2, 2, 2, 2, 2, 1, 3, 1, 1, 2,
    ),
    (
        0, 1, 2, 1, 3, 1, 3, 1, 2, 2, 2, 2, 2, 2, 2, 2, 3, 2, 2, 2, 2, 2, 2, 2,
        2, 1, 3, 1, 3, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 3, 1, 3, 1, 2, 2, 2, 2,
        2, 2, 2, 2, 2, 1, 3, 1, 3, 1, 1, 1, 1, 2, 2, 2, 2, 2, 1, 3, 1, 1, 2,
    ),
    (
        1, 2, 1, 3, 1, 3, 1, 3, 1, 3, 1, 3, 1, 3, 1, 3, 1, 3, 1, 3, 1, 3, 1, 3,
        1, 3, 1, 3, 1, 2, 2, 2, 1, 3, 1, 3, 1, 3, 1, 3, 1, 3, 1, 2, 2, 2, 1, 3,
        1, 3, 1, 3, 1, 3, 1, 3, 1, 3, 2, 2, 1, 3, 1, 2, 2, 2, 1, 2,
    ),
    (59, 1, 26, 1, 28, 1, 2, 1, 12),
    (
        0, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 3, 1, 3, 1, 3, 1, 2, 2, 2, 2,
        2, 2, 2, 2, 2, 2, 2, 1, 3, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 3, 1,
        2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 5, 1, 1, 2, 2, 1, 3, 1, 2, 1, 2,
    ),
    (
        0, 12, 1, 3, 1, 3, 1, 5, 1, 11, 1, 3, 1, 3, 1, 18, 1, 3, 1, 3, 1, 18,
        1, 3, 1, 3, 1, 27, 1, 2,
    ),
    (
        1, 2, 2, 2, 2, 1, 2, 2, 2, 2, 2, 2, 2, 3, 1, 3, 2, 2, 2, 2, 2, 2, 2, 2,
        2, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 2, 2, 2, 2, 2, 2, 2, 2,
        2, 2, 2, 2, 2, 1, 2, 2, 2, 15, 2, 4,
    ),
    (
        0, 1, 2, 2, 2, 2, 1, 3, 1, 3, 1, 3, 1, 2, 2, 2, 3, 2, 2, 2, 1, 3, 1, 3,
        1, 3, 1, 2, 2, 2, 2, 2, 2, 2, 1, 3, 1, 3, 1, 3, 1, 2, 2, 2, 2, 2, 2, 2,
        2, 2, 1, 3, 1, 3, 1, 2, 2, 2, 15, 2, 4,
    ),
    (
        1, 1, 3, 1, 3, 1, 14, 1, 3, 1, 1, 1, 3, 1, 14, 1, 3, 1, 3, 1, 3, 1, 18,
        1, 3, 1, 3, 1, 3, 1, 14, 1, 3, 15, 1, 2, 1, 1,
    ),
    (
        0, 1, 1, 3, 1, 3, 1, 10, 1, 3, 1, 3, 1, 1, 1, 3, 1, 3, 1, 10, 1, 3, 1,
        3, 1, 3, 1, 3, 1, 14, 1, 3, 1, 3, 1, 3, 1, 3, 1, 10, 1, 20, 1, 1, 1,
    ),
    (
        1, 2, 2, 1, 3, 1, 3, 1, 3, 1, 2, 2, 2, 2, 2, 3, 2, 2, 2, 2, 2, 1, 3, 1,
        3, 1, 3, 1, 2, 2, 2, 2, 2, 2, 2, 1, 3, 1, 3, 1, 3, 1, 3, 1, 2, 2, 2, 2,
        2, 2, 2, 1, 3, 1, 3, 1, 20, 3,
    ),
)


def _decode_bs_month_days(bs_year: int, bs_month: int) -> int:
    """Decode the number of days in (bs_year, bs_month) from run-length data."""
    total_years = bs_year + 1 - MINYEAR
    year_count = 0
    month_data = EXTRACTED_BS_MONTH_DATA[bs_month - 1]
    for idx, span in enumerate(month_data):
        if span == 0:
            continue
        upper_index = idx % 2
        year_count += span
        if total_years <= year_count:
            days = BS_MONTH_UPPER_DAYS[bs_month - 1][upper_index]
            if bs_month == 5 and bs_year in (2085, 2088):
                return days - 2
            return days
    raise ValueError(f"No calendar data for BS {bs_year}-{bs_month:02d}")


# Precomputed month lengths for every year in [MINYEAR, MAXYEAR].
BS_MONTH_DAYS_TABLE: tuple[tuple[int, ...], ...] = tuple(
    tuple(_decode_bs_month_days(year, month) for month in range(1, 13))
    for year in range(MINYEAR, MAXYEAR + 1)
)
BS_MONTH_DAYS: dict[int, tuple[int, ...]] = {
    MINYEAR + idx: months for idx, months in enumerate(BS_MONTH_DAYS_TABLE)
}


def _build_month_start_offsets() -> tuple[tuple[int, ...], ...]:
    table: list[tuple[int, ...]] = []
    for months in BS_MONTH_DAYS_TABLE:
        offsets: list[int] = []
        acc = 0
        for dim in months:
            offsets.append(acc)
            acc += dim
        table.append(tuple(offsets))
    return tuple(table)


# Precomputed 0-based cumulative day offset for the 1st of each month (0..11).
MONTH_START_OFFSETS: tuple[tuple[int, ...], ...] = _build_month_start_offsets()


def _build_year_start_ordinals() -> tuple[tuple[int, ...], int]:
    ordinals: list[int] = []
    running = MIN_AD_ORDINAL
    for months in BS_MONTH_DAYS_TABLE:
        ordinals.append(running)
        running += sum(months)
    return tuple(ordinals), running - 1


# Precomputed cumulative Gregorian ordinal for BS (year, 1, 1).
# Summing BS_MONTH_DAYS directly guarantees BS <-> AD is 100% bijective
# across 1970..2100 BS (avoiding the 2087/2088/2100 JS drift bugs).
YEAR_START_ORDINAL, MAX_AD_ORDINAL = _build_year_start_ordinals()
MAX_AD_DATE: _dt.date = _dt.date.fromordinal(MAX_AD_ORDINAL)
