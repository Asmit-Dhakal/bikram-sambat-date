"""Formatting (strftime) and parsing (strptime) for Bikram Sambat dates."""

from __future__ import annotations

import datetime as _dt
import re
from typing import Any

from ._converter import (
    bs_day_of_year,
    bs_to_ordinal,
    from_devanagari_digits,
    get_bs_year_days,
    ordinal_to_bs,
    to_devanagari_digits,
)
from ._data import (
    BS_MONTHS_EN,
    BS_MONTHS_EN_ABBR,
    BS_MONTHS_EN_ALIASES,
    BS_MONTHS_NP,
    BS_MONTHS_NP_ALIASES,
    WEEKDAYS_EN,
    WEEKDAYS_EN_ABBR,
    WEEKDAYS_NP,
    WEEKDAYS_NP_ALIASES,
)
from ._timezone import NEPAL_TIME_UTC_OFFSET, NPT

_ASCII_DIGIT_SET = "0-9"
_NP_DIGIT_SET = "०-९"
_ANY_DIGIT = f"[{_ASCII_DIGIT_SET}{_NP_DIGIT_SET}]"


def _format_utc_offset(offset: _dt.timedelta | None) -> str:
    if offset is None:
        return ""
    total_seconds = int(offset.total_seconds())
    sign = "+" if total_seconds >= 0 else "-"
    total_seconds = abs(total_seconds)
    hours, rem = divmod(total_seconds, 3600)
    minutes, seconds = divmod(rem, 60)
    if seconds:
        return f"{sign}{hours:02d}{minutes:02d}{seconds:02d}"
    return f"{sign}{hours:02d}{minutes:02d}"


def format_bs(
    fmt: str,
    *,
    year: int,
    month: int,
    day: int,
    weekday: int,
    hour: int = 0,
    minute: int = 0,
    second: int = 0,
    microsecond: int = 0,
    tzinfo: _dt.tzinfo | None = None,
    dt_obj: Any = None,
) -> str:
    """Format BS date/datetime components using standard and Nepali directives."""
    if not isinstance(fmt, str):
        raise TypeError(f"strftime() argument 1 must be str, not {type(fmt).__name__}")

    yday = bs_day_of_year(year, month, day)
    sun_weekday = (weekday + 1) % 7  # 0=Sunday .. 6=Saturday
    hour12 = hour % 12 or 12
    ampm = "AM" if hour < 12 else "PM"

    tokens: dict[str, str] = {
        "Y": f"{year:04d}",
        "y": f"{year % 100:02d}",
        "m": f"{month:02d}",
        "-m": str(month),
        "B": BS_MONTHS_EN[month - 1],
        "b": BS_MONTHS_EN_ABBR[month - 1],
        "d": f"{day:02d}",
        "-d": str(day),
        "j": f"{yday:03d}",
        "-j": str(yday),
        "A": WEEKDAYS_EN[weekday],
        "a": WEEKDAYS_EN_ABBR[weekday],
        "w": str(sun_weekday),
        "H": f"{hour:02d}",
        "-H": str(hour),
        "I": f"{hour12:02d}",
        "-I": str(hour12),
        "p": ampm,
        "M": f"{minute:02d}",
        "-M": str(minute),
        "S": f"{second:02d}",
        "-S": str(second),
        "f": f"{microsecond:06d}",
        "U": f"{(yday + 6 - sun_weekday) // 7:02d}",
        "W": f"{(yday + 6 - weekday) // 7:02d}",
        "K": to_devanagari_digits(f"{year:04d}"),
        "k": to_devanagari_digits(f"{year % 100:02d}"),
        "n": to_devanagari_digits(f"{month:02d}"),
        "-n": to_devanagari_digits(month),
        "N": BS_MONTHS_NP[month - 1],
        "D": to_devanagari_digits(f"{day:02d}"),
        "-D": to_devanagari_digits(day),
        "G": WEEKDAYS_NP[weekday],
        "%": "%",
    }

    out: list[str] = []
    i = 0
    n = len(fmt)
    while i < n:
        ch = fmt[i]
        if ch != "%":
            out.append(ch)
            i += 1
            continue
        if i + 1 >= n:
            out.append("%")
            break
        code = fmt[i + 1]
        step = 2
        if code == "-" and i + 2 < n:
            code = "-" + fmt[i + 2]
            step = 3

        if code == "z":
            offset = dt_obj.utcoffset() if (tzinfo is not None and dt_obj is not None) else None
            out.append(_format_utc_offset(offset))
        elif code == "Z":
            name = dt_obj.tzname() if (tzinfo is not None and dt_obj is not None) else None
            out.append(name or "")
        elif code == "c":
            out.append(
                f"{WEEKDAYS_EN_ABBR[weekday]} {BS_MONTHS_EN_ABBR[month - 1]} "
                f"{day:2d} {hour:02d}:{minute:02d}:{second:02d} {year:04d}"
            )
        elif code == "x":
            out.append(f"{month:02d}/{day:02d}/{year % 100:02d}")
        elif code == "X":
            out.append(f"{hour:02d}:{minute:02d}:{second:02d}")
        elif code in tokens:
            out.append(tokens[code])
        else:
            out.append("%" + code)
        i += step

    return "".join(out)


def _month_en_regex() -> str:
    names = sorted(
        {*BS_MONTHS_EN, *BS_MONTHS_EN_ALIASES.keys()},
        key=len,
        reverse=True,
    )
    return "|".join(re.escape(n) for n in names)


def _month_np_regex() -> str:
    names = sorted(BS_MONTHS_NP_ALIASES.keys(), key=len, reverse=True)
    return "|".join(re.escape(n) for n in names)


def _weekday_np_regex() -> str:
    names = sorted(WEEKDAYS_NP_ALIASES.keys(), key=len, reverse=True)
    return "|".join(re.escape(n) for n in names)


_DIRECTIVE_PATTERNS: dict[str, str] = {
    "Y": rf"{_ANY_DIGIT}{{4}}",
    "K": rf"{_ANY_DIGIT}{{4}}",
    "y": rf"{_ANY_DIGIT}{{2}}",
    "k": rf"{_ANY_DIGIT}{{2}}",
    "m": rf"{_ANY_DIGIT}{{1,2}}",
    "n": rf"{_ANY_DIGIT}{{1,2}}",
    "d": rf"{_ANY_DIGIT}{{1,2}}",
    "D": rf"{_ANY_DIGIT}{{1,2}}",
    "j": rf"{_ANY_DIGIT}{{1,3}}",
    "H": rf"{_ANY_DIGIT}{{1,2}}",
    "I": rf"{_ANY_DIGIT}{{1,2}}",
    "M": rf"{_ANY_DIGIT}{{1,2}}",
    "S": rf"{_ANY_DIGIT}{{1,2}}",
    "f": rf"{_ANY_DIGIT}{{1,6}}",
    "w": r"[0-6]",
    "p": r"AM|PM|am|pm",
    "B": _month_en_regex(),
    "b": "|".join(re.escape(m) for m in BS_MONTHS_EN_ABBR),
    "N": _month_np_regex(),
    "A": "|".join(re.escape(d) for d in WEEKDAYS_EN),
    "a": "|".join(re.escape(d) for d in WEEKDAYS_EN_ABBR),
    "G": _weekday_np_regex(),
    "z": r"[+-]\d{2}:?\d{2}(?::?\d{2})?|Z",
    "Z": r"[A-Za-z0-9_/+:-]+",
}

_EN_ABBR_TO_MONTH = {m.lower(): idx for idx, m in enumerate(BS_MONTHS_EN_ABBR, start=1)}


_UNPADDED_DIRECTIVES = frozenset({"m", "d", "j", "H", "I", "M", "S", "n", "D"})
_TZ_OFFSET_RE = re.compile(r"^[+-]\d{2}:?\d{2}(?::?\d{2})?$")


def _parse_tz_offset(raw: str) -> _dt.timezone:
    if raw.upper() == "Z":
        return _dt.timezone.utc
    sign = 1 if raw[0] == "+" else -1
    digits = raw[1:].replace(":", "")
    hours = int(digits[0:2])
    minutes = int(digits[2:4])
    seconds = int(digits[4:6]) if len(digits) == 6 else 0
    delta = _dt.timedelta(hours=hours, minutes=minutes, seconds=seconds) * sign
    return _dt.timezone(delta)


def _parse_tz_name(raw: str) -> _dt.tzinfo | None:
    upper = raw.upper()
    if upper in ("UTC", "GMT"):
        return _dt.timezone.utc
    if upper == "NPT":
        return NPT
    if upper.startswith("UTC") and _TZ_OFFSET_RE.match(raw[3:]):
        tz = _parse_tz_offset(raw[3:])
        return NPT if tz.utcoffset(None) == NEPAL_TIME_UTC_OFFSET else tz
    return None


def parse_bs(date_string: str, fmt: str) -> dict[str, Any]:
    """Parse date_string according to fmt and return datetime field values."""
    if not isinstance(date_string, str):
        raise TypeError(f"strptime() argument 1 must be str, not {type(date_string).__name__}")
    if not isinstance(fmt, str):
        raise TypeError(f"strptime() argument 2 must be str, not {type(fmt).__name__}")

    regex_parts: list[str] = ["^"]
    groups: list[tuple[str, str]] = []
    i = 0
    n = len(fmt)
    while i < n:
        ch = fmt[i]
        if ch.isspace():
            while i < n and fmt[i].isspace():
                i += 1
            regex_parts.append(r"\s+")
            continue
        if ch != "%":
            regex_parts.append(re.escape(ch))
            i += 1
            continue
        if i + 1 >= n:
            raise ValueError("stray '%' at end of format string")
        code = fmt[i + 1]
        i += 2
        if code == "-" and i < n and fmt[i] in _UNPADDED_DIRECTIVES:
            code = fmt[i]
            i += 1
        if code == "%":
            regex_parts.append("%")
            continue
        if code not in _DIRECTIVE_PATTERNS:
            raise ValueError(f"'{code}' is a bad directive in format '{fmt}'")
        group_name = f"g{len(groups)}"
        groups.append((code, group_name))
        regex_parts.append(f"(?P<{group_name}>{_DIRECTIVE_PATTERNS[code]})")

    regex_parts.append("$")
    pattern = re.compile("".join(regex_parts), re.IGNORECASE)
    match = pattern.match(date_string)
    if match is None:
        raise ValueError(
            f"time data {date_string!r} does not match format {fmt!r}"
        )

    year: int | None = None
    month: int | None = None
    day: int | None = None
    yday: int | None = None
    hour: int = 0
    hour12: int | None = None
    ampm: str | None = None
    minute: int = 0
    second: int = 0
    microsecond: int = 0
    tzinfo: _dt.tzinfo | None = None

    for code, gname in groups:
        val = match.group(gname)
        ascii_val = from_devanagari_digits(val)
        if code in ("Y", "K"):
            year = int(ascii_val)
        elif code in ("y", "k"):
            if year is None:
                year = 2000 + int(ascii_val)
        elif code in ("m", "n"):
            month = int(ascii_val)
        elif code == "B":
            month = BS_MONTHS_EN_ALIASES[val.lower()]
        elif code == "b":
            month = _EN_ABBR_TO_MONTH[val.lower()]
        elif code == "N":
            month = BS_MONTHS_NP_ALIASES[val]
        elif code in ("d", "D"):
            day = int(ascii_val)
        elif code == "j":
            yday = int(ascii_val)
        elif code == "H":
            hour = int(ascii_val)
        elif code == "I":
            hour12 = int(ascii_val)
        elif code == "p":
            ampm = val.upper()
        elif code == "M":
            minute = int(ascii_val)
        elif code == "S":
            second = int(ascii_val)
        elif code == "f":
            microsecond = int(ascii_val.ljust(6, "0"))
        elif code == "z":
            tzinfo = _parse_tz_offset(val)
        elif code == "Z" and tzinfo is None:
            tzinfo = _parse_tz_name(val)

    resolved_year = 1970 if year is None else year
    if yday is not None and month is None and day is None:
        max_yday = get_bs_year_days(resolved_year)
        if not (1 <= yday <= max_yday):
            raise ValueError(f"day of year {yday} out of range for BS {resolved_year} (1..{max_yday})")
        resolved_year, month, day = ordinal_to_bs(bs_to_ordinal(resolved_year, 1, 1) + yday - 1)

    if hour12 is not None:
        if not (1 <= hour12 <= 12):
            raise ValueError(f"hour12 out of range: {hour12}")
        if ampm == "PM":
            hour = 12 if hour12 == 12 else hour12 + 12
        elif ampm == "AM":
            hour = 0 if hour12 == 12 else hour12
        else:
            hour = hour12

    return {
        "year": resolved_year,
        "month": 1 if month is None else month,
        "day": 1 if day is None else day,
        "hour": hour,
        "minute": minute,
        "second": second,
        "microsecond": microsecond,
        "tzinfo": tzinfo,
    }
