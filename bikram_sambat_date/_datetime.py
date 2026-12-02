"""Bikram Sambat date and datetime classes mirroring Python's datetime module."""

from __future__ import annotations

import datetime as _dt
import time as _time
from typing import ClassVar

from ._converter import (
    _check_int,
    bs_day_of_year,
    bs_to_ordinal,
    convert_bs_to_ad,
    ordinal_to_bs,
)
from ._data import BS_MONTH_DAYS, MAXYEAR, MINYEAR
from ._format import format_bs, parse_bs
from ._timezone import NPT
from .calendar import month as _format_month_calendar

_TIME_FIELDS = ("hour", "minute", "second", "microsecond")


def _validate_time_fields(
    hour: int,
    minute: int,
    second: int,
    microsecond: int,
    tzinfo: _dt.tzinfo | None,
    fold: int,
) -> tuple[int, int, int, int, _dt.tzinfo | None, int]:
    hour = _check_int(hour, "hour")
    minute = _check_int(minute, "minute")
    second = _check_int(second, "second")
    microsecond = _check_int(microsecond, "microsecond")
    fold = _check_int(fold, "fold")

    if not (0 <= hour <= 23):
        raise ValueError(f"hour must be in 0..23, got {hour}")
    if not (0 <= minute <= 59):
        raise ValueError(f"minute must be in 0..59, got {minute}")
    if not (0 <= second <= 59):
        raise ValueError(f"second must be in 0..59, got {second}")
    if not (0 <= microsecond <= 999_999):
        raise ValueError(f"microsecond must be in 0..999999, got {microsecond}")
    if tzinfo is not None and not isinstance(tzinfo, _dt.tzinfo):
        raise TypeError("tzinfo argument must be None or of a tzinfo subclass")
    if fold not in (0, 1):
        raise ValueError(f"fold must be either 0 or 1, got {fold}")
    return hour, minute, second, microsecond, tzinfo, fold


def _parse_iso_date_part(text: str) -> tuple[int, int, int]:
    """Parse ASCII YYYY-MM-DD or YYYYMMDD into (year, month, day)."""
    if len(text) == 10 and text[4] == "-" and text[7] == "-":
        parts = (text[0:4], text[5:7], text[8:10])
    elif len(text) == 8:
        parts = (text[0:4], text[4:6], text[6:8])
    else:
        raise ValueError(f"Invalid isoformat string: {text!r}")
    if not all(part.isascii() and part.isdigit() for part in parts):
        raise ValueError(f"Invalid isoformat string: {text!r}")
    return int(parts[0]), int(parts[1]), int(parts[2])


class date:
    """Bikram Sambat date (year, month, day), mirroring datetime.date."""

    min: ClassVar[date]
    max: ClassVar[date]
    resolution: ClassVar[_dt.timedelta] = _dt.timedelta(days=1)

    __slots__ = ("_day", "_hashcode", "_month", "_year")

    def __init__(self, year: int, month: int, day: int) -> None:
        # Validate via bs_to_ordinal? Better: validate fields directly without extra sum.
        from ._converter import validate_bs_date

        y, m, d = validate_bs_date(year, month, day)
        self._year = y
        self._month = m
        self._day = d
        self._hashcode = -1

    @property
    def year(self) -> int:
        return self._year

    @property
    def month(self) -> int:
        return self._month

    @property
    def day(self) -> int:
        return self._day

    @classmethod
    def today(cls) -> date:
        """Return the current BS date in Nepal Standard Time (UTC+05:45)."""
        return cls.from_datetime_date(_dt.datetime.now(NPT).date())

    @classmethod
    def fromtimestamp(cls, timestamp: float) -> date:
        """Return the BS date corresponding to a POSIX timestamp (in Nepal Time)."""
        return cls.from_datetime_date(_dt.datetime.fromtimestamp(timestamp, tz=NPT).date())

    @classmethod
    def fromordinal(cls, n: int) -> date:
        """Construct a BS date from a proleptic Gregorian ordinal."""
        y, m, d = ordinal_to_bs(n)
        return cls(y, m, d)

    @classmethod
    def fromisoformat(cls, date_string: str) -> date:
        """Construct a BS date from an ISO 8601 string (YYYY-MM-DD or YYYYMMDD)."""
        if not isinstance(date_string, str):
            raise TypeError("fromisoformat: argument must be str")
        y, m, d = _parse_iso_date_part(date_string)
        return cls(y, m, d)

    @classmethod
    def from_datetime_date(cls, from_date: _dt.date) -> date:
        """Convert a standard Python datetime.date (AD) to a BS date."""
        if not isinstance(from_date, _dt.date):
            raise TypeError(
                f"from_datetime_date() argument must be datetime.date, not {type(from_date).__name__}"
            )
        # Note: datetime.datetime is a subclass of datetime.date; preserve date part.
        y, m, d = ordinal_to_bs(from_date.toordinal())
        return cls(y, m, d)

    @classmethod
    def from_ad(cls, ad_date: _dt.date) -> date:
        """Alias for from_datetime_date()."""
        return cls.from_datetime_date(ad_date)

    def to_datetime_date(self) -> _dt.date:
        """Convert this BS date to a standard Python datetime.date (AD)."""
        return convert_bs_to_ad(self._year, self._month, self._day)

    def to_ad(self) -> _dt.date:
        """Alias for to_datetime_date()."""
        return self.to_datetime_date()

    def toordinal(self) -> int:
        """Return the proleptic Gregorian ordinal of the equivalent AD date."""
        return bs_to_ordinal(self._year, self._month, self._day)

    def weekday(self) -> int:
        """Return day of the week, where Monday == 0 ... Sunday == 6."""
        return (self.toordinal() + 6) % 7

    def isoweekday(self) -> int:
        """Return day of the week, where Monday == 1 ... Sunday == 7."""
        return self.weekday() + 1

    def timetuple(self) -> _time.struct_time:
        """Return a time.struct_time compatible with BS year/month/day."""
        yday = bs_day_of_year(self._year, self._month, self._day)
        return _time.struct_time(
            (self._year, self._month, self._day, 0, 0, 0, self.weekday(), yday, -1)
        )

    def replace(
        self,
        year: int | None = None,
        month: int | None = None,
        day: int | None = None,
    ) -> date:
        """Return a new date with specified fields replaced."""
        return date(
            self._year if year is None else year,
            self._month if month is None else month,
            self._day if day is None else day,
        )

    def isoformat(self) -> str:
        """Return the BS date formatted as YYYY-MM-DD."""
        return f"{self._year:04d}-{self._month:02d}-{self._day:02d}"

    def ctime(self) -> str:
        """Return ctime()-style representation for this BS date."""
        return format_bs(
            "%a %b %d 00:00:00 %Y",
            year=self._year,
            month=self._month,
            day=self._day,
            weekday=self.weekday(),
        )

    def strftime(self, fmt: str) -> str:
        """Format this BS date according to fmt."""
        return format_bs(
            fmt,
            year=self._year,
            month=self._month,
            day=self._day,
            weekday=self.weekday(),
        )

    def calendar(self, *, nepali: bool = False) -> str:
        """Return the formatted monthly calendar grid for this date's BS month."""
        return _format_month_calendar(self._year, self._month, nepali=nepali)

    def fiscal_year(self) -> tuple[int, int]:
        """Return the Nepali fiscal year (start_year, end_year) for this date."""
        if self._month >= 4:
            return (self._year, self._year + 1)
        return (self._year - 1, self._year)

    def fiscal_quarter(self) -> int:
        """Return the Nepali fiscal quarter (1..4), where Q1 starts Shrawan 1."""
        return ((self._month - 4) % 12) // 3 + 1

    def __format__(self, fmt: str) -> str:
        if not isinstance(fmt, str):
            raise TypeError(f"must be str, not {type(fmt).__name__}")
        if not fmt:
            return str(self)
        return self.strftime(fmt)

    def __str__(self) -> str:
        return self.isoformat()

    def __repr__(self) -> str:
        return f"bikram_sambat_date.date({self._year}, {self._month}, {self._day})"

    def _cmp_key(self) -> tuple[int, int, int]:
        return (self._year, self._month, self._day)

    def __eq__(self, other: object) -> bool:
        if isinstance(other, date) and not isinstance(other, datetime):
            return self._cmp_key() == other._cmp_key()
        return NotImplemented

    def __lt__(self, other: object) -> bool:
        if isinstance(other, date) and not isinstance(other, datetime):
            return self._cmp_key() < other._cmp_key()
        return NotImplemented

    def __le__(self, other: object) -> bool:
        if isinstance(other, date) and not isinstance(other, datetime):
            return self._cmp_key() <= other._cmp_key()
        return NotImplemented

    def __gt__(self, other: object) -> bool:
        if isinstance(other, date) and not isinstance(other, datetime):
            return self._cmp_key() > other._cmp_key()
        return NotImplemented

    def __ge__(self, other: object) -> bool:
        if isinstance(other, date) and not isinstance(other, datetime):
            return self._cmp_key() >= other._cmp_key()
        return NotImplemented

    def __hash__(self) -> int:
        if self._hashcode == -1:
            self._hashcode = hash(self._cmp_key())
        return self._hashcode

    def __add__(self, other: object) -> date:
        if isinstance(other, _dt.timedelta):
            return date.fromordinal(self.toordinal() + other.days)
        return NotImplemented

    __radd__ = __add__

    def __sub__(self, other: object):
        if isinstance(other, _dt.timedelta):
            return date.fromordinal(self.toordinal() - other.days)
        if isinstance(other, date) and not isinstance(other, datetime):
            return _dt.timedelta(days=self.toordinal() - other.toordinal())
        return NotImplemented


date.min = date(MINYEAR, 1, 1)
date.max = date(MAXYEAR, 12, BS_MONTH_DAYS[MAXYEAR][11])


class datetime(date):
    """Bikram Sambat date + time, mirroring datetime.datetime."""

    min: ClassVar[datetime]
    max: ClassVar[datetime]
    resolution: ClassVar[_dt.timedelta] = _dt.timedelta(microseconds=1)

    __slots__ = ("_fold", "_hour", "_microsecond", "_minute", "_second", "_tzinfo")

    def __init__(
        self,
        year: int,
        month: int,
        day: int,
        hour: int = 0,
        minute: int = 0,
        second: int = 0,
        microsecond: int = 0,
        tzinfo: _dt.tzinfo | None = None,
        *,
        fold: int = 0,
    ) -> None:
        super().__init__(year, month, day)
        h, m, s, us, tz, fl = _validate_time_fields(
            hour, minute, second, microsecond, tzinfo, fold
        )
        self._hour = h
        self._minute = m
        self._second = s
        self._microsecond = us
        self._tzinfo = tz
        self._fold = fl

    @property
    def hour(self) -> int:
        return self._hour

    @property
    def minute(self) -> int:
        return self._minute

    @property
    def second(self) -> int:
        return self._second

    @property
    def microsecond(self) -> int:
        return self._microsecond

    @property
    def tzinfo(self) -> _dt.tzinfo | None:
        return self._tzinfo

    @property
    def fold(self) -> int:
        return self._fold

    @classmethod
    def today(cls) -> datetime:
        """Return current BS datetime (naive, in Nepal Standard Time UTC+05:45)."""
        return cls.now()

    @classmethod
    def now(cls, tz: _dt.tzinfo | None = None) -> datetime:
        """Return current BS datetime; naive in Nepal Time (UTC+05:45) if tz is None."""
        if tz is None:
            ad_dt = _dt.datetime.now(NPT).replace(tzinfo=None)
        else:
            ad_dt = _dt.datetime.now(tz)
        return cls.from_datetime_datetime(ad_dt)

    @classmethod
    def utcnow(cls) -> datetime:
        """Return naive BS datetime representing current UTC time."""
        ad_dt = _dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None)
        return cls.from_datetime_datetime(ad_dt)

    @classmethod
    def fromtimestamp(cls, timestamp: float, tz: _dt.tzinfo | None = None) -> datetime:
        """Construct a BS datetime from a POSIX timestamp (Nepal Time if tz is None)."""
        if tz is None:
            ad_dt = _dt.datetime.fromtimestamp(timestamp, tz=NPT).replace(tzinfo=None)
        else:
            ad_dt = _dt.datetime.fromtimestamp(timestamp, tz=tz)
        return cls.from_datetime_datetime(ad_dt)

    @classmethod
    def utcfromtimestamp(cls, timestamp: float) -> datetime:
        """Construct a naive BS datetime from a UTC POSIX timestamp."""
        ad_dt = _dt.datetime.fromtimestamp(timestamp, tz=_dt.timezone.utc).replace(tzinfo=None)
        return cls.from_datetime_datetime(ad_dt)

    @classmethod
    def fromordinal(cls, n: int) -> datetime:
        """Construct a BS datetime at 00:00:00 from a Gregorian ordinal."""
        y, m, d = ordinal_to_bs(n)
        return cls(y, m, d)

    @classmethod
    def combine(
        cls,
        bs_date: date,
        time_obj: _dt.time,
        tzinfo: _dt.tzinfo | None = ...,  # type: ignore[assignment]
    ) -> datetime:
        """Combine a bikram_sambat_date.date and datetime.time into a bikram_sambat_date.datetime."""
        if not isinstance(bs_date, date):
            raise TypeError(
                f"combine() argument 1 must be bikram_sambat_date.date, not {type(bs_date).__name__}"
            )
        if not isinstance(time_obj, _dt.time):
            raise TypeError(
                f"combine() argument 2 must be datetime.time, not {type(time_obj).__name__}"
            )
        tz = time_obj.tzinfo if tzinfo is ... else tzinfo
        return cls(
            bs_date.year,
            bs_date.month,
            bs_date.day,
            time_obj.hour,
            time_obj.minute,
            time_obj.second,
            time_obj.microsecond,
            tz,
            fold=time_obj.fold,
        )

    @classmethod
    def from_datetime_datetime(cls, from_dt: _dt.datetime) -> datetime:
        """Convert a standard Python datetime.datetime (AD) to a BS datetime."""
        if not isinstance(from_dt, _dt.datetime):
            raise TypeError(
                f"from_datetime_datetime() argument must be datetime.datetime, not {type(from_dt).__name__}"
            )
        y, m, d = ordinal_to_bs(from_dt.toordinal())
        return cls(
            y,
            m,
            d,
            from_dt.hour,
            from_dt.minute,
            from_dt.second,
            from_dt.microsecond,
            from_dt.tzinfo,
            fold=from_dt.fold,
        )

    @classmethod
    def from_ad(cls, ad_date: _dt.date) -> datetime:
        """Alias for from_datetime_datetime() (also accepts datetime.date at 00:00:00)."""
        if isinstance(ad_date, _dt.datetime):
            return cls.from_datetime_datetime(ad_date)
        if isinstance(ad_date, _dt.date):
            y, m, d = ordinal_to_bs(ad_date.toordinal())
            return cls(y, m, d)
        raise TypeError(
            f"from_ad() argument must be datetime.date or datetime.datetime, not {type(ad_date).__name__}"
        )

    @classmethod
    def fromisoformat(cls, date_string: str) -> datetime:
        """Construct a BS datetime from an ISO 8601 string."""
        if not isinstance(date_string, str):
            raise TypeError("fromisoformat: argument must be str")
        sep_idx = -1
        for sep in ("T", "t", " "):
            idx = date_string.find(sep)
            if idx != -1:
                sep_idx = idx
                break
        if sep_idx == -1:
            y, m, d = _parse_iso_date_part(date_string)
            return cls(y, m, d)

        date_part = date_string[:sep_idx]
        time_part = date_string[sep_idx + 1 :]
        if time_part.endswith(("Z", "z")):
            time_part = time_part[:-1] + "+00:00"
        y, m, d = _parse_iso_date_part(date_part)
        # Delegate time-part parsing to datetime.time.fromisoformat for full ISO parity.
        parsed_time = _dt.time.fromisoformat(time_part)
        return cls(
            y,
            m,
            d,
            parsed_time.hour,
            parsed_time.minute,
            parsed_time.second,
            parsed_time.microsecond,
            parsed_time.tzinfo,
            fold=parsed_time.fold,
        )

    @classmethod
    def strptime(cls, date_string: str, fmt: str) -> datetime:
        """Parse a BS datetime string according to fmt."""
        parsed = parse_bs(date_string, fmt)
        return cls(**parsed)

    def date(self) -> date:
        """Return a bikram_sambat_date.date object with the same year, month, and day."""
        return date(self._year, self._month, self._day)

    def time(self) -> _dt.time:
        """Return a datetime.time object with tzinfo=None."""
        return _dt.time(
            self._hour, self._minute, self._second, self._microsecond, fold=self._fold
        )

    def timetz(self) -> _dt.time:
        """Return a datetime.time object preserving tzinfo."""
        return _dt.time(
            self._hour,
            self._minute,
            self._second,
            self._microsecond,
            self._tzinfo,
            fold=self._fold,
        )

    def to_datetime_datetime(self) -> _dt.datetime:
        """Convert this BS datetime to a standard Python datetime.datetime (AD)."""
        ad_date = convert_bs_to_ad(self._year, self._month, self._day)
        return _dt.datetime(
            ad_date.year,
            ad_date.month,
            ad_date.day,
            self._hour,
            self._minute,
            self._second,
            self._microsecond,
            self._tzinfo,
            fold=self._fold,
        )

    def to_datetime_date(self) -> _dt.date:
        """Convert the date portion to a standard Python datetime.date (AD)."""
        return convert_bs_to_ad(self._year, self._month, self._day)

    def to_ad(self) -> _dt.datetime:
        """Alias for to_datetime_datetime()."""
        return self.to_datetime_datetime()

    def utcoffset(self) -> _dt.timedelta | None:
        if self._tzinfo is None:
            return None
        return self._tzinfo.utcoffset(self.to_datetime_datetime())

    def dst(self) -> _dt.timedelta | None:
        if self._tzinfo is None:
            return None
        return self._tzinfo.dst(self.to_datetime_datetime())

    def tzname(self) -> str | None:
        if self._tzinfo is None:
            return None
        return self._tzinfo.tzname(self.to_datetime_datetime())

    def astimezone(self, tz: _dt.tzinfo | None = None) -> datetime:
        """Convert to another timezone (defaults to Nepal Time NPT if tz is None)."""
        target_tz = NPT if tz is None else tz
        ad_dt = self.to_datetime_datetime()
        if ad_dt.tzinfo is None:
            ad_dt = ad_dt.replace(tzinfo=NPT)
        return datetime.from_datetime_datetime(ad_dt.astimezone(target_tz))

    def timestamp(self) -> float:
        """Return POSIX timestamp (treats naive BS datetime as Nepal Time UTC+05:45)."""
        ad_dt = self.to_datetime_datetime()
        if ad_dt.tzinfo is None:
            ad_dt = ad_dt.replace(tzinfo=NPT)
        return ad_dt.timestamp()

    def timetuple(self) -> _time.struct_time:
        yday = bs_day_of_year(self._year, self._month, self._day)
        dst_flag = -1
        if self._tzinfo is not None:
            dst_delta = self.dst()
            if dst_delta is not None:
                dst_flag = 1 if dst_delta else 0
        return _time.struct_time(
            (
                self._year,
                self._month,
                self._day,
                self._hour,
                self._minute,
                self._second,
                self.weekday(),
                yday,
                dst_flag,
            )
        )

    def replace(
        self,
        year: int | None = None,
        month: int | None = None,
        day: int | None = None,
        hour: int | None = None,
        minute: int | None = None,
        second: int | None = None,
        microsecond: int | None = None,
        tzinfo: _dt.tzinfo | None = ...,  # type: ignore[assignment]
        *,
        fold: int | None = None,
    ) -> datetime:
        """Return a new datetime with specified fields replaced."""
        return datetime(
            self._year if year is None else year,
            self._month if month is None else month,
            self._day if day is None else day,
            self._hour if hour is None else hour,
            self._minute if minute is None else minute,
            self._second if second is None else second,
            self._microsecond if microsecond is None else microsecond,
            self._tzinfo if tzinfo is ... else tzinfo,
            fold=self._fold if fold is None else fold,
        )

    def isoformat(self, sep: str = "T", timespec: str = "auto") -> str:
        """Return the BS datetime formatted in ISO 8601 format."""
        if not isinstance(sep, str) or len(sep) != 1:
            raise TypeError("isoformat() argument 1 must be a unicode character, not str")
        ad_time_str = self.timetz().isoformat(timespec=timespec)
        return f"{self._year:04d}-{self._month:02d}-{self._day:02d}{sep}{ad_time_str}"

    def ctime(self) -> str:
        return format_bs(
            "%a %b %d %H:%M:%S %Y",
            year=self._year,
            month=self._month,
            day=self._day,
            weekday=self.weekday(),
            hour=self._hour,
            minute=self._minute,
            second=self._second,
            microsecond=self._microsecond,
        )

    def strftime(self, fmt: str) -> str:
        """Format this BS datetime according to fmt."""
        return format_bs(
            fmt,
            year=self._year,
            month=self._month,
            day=self._day,
            weekday=self.weekday(),
            hour=self._hour,
            minute=self._minute,
            second=self._second,
            microsecond=self._microsecond,
            tzinfo=self._tzinfo,
            dt_obj=self,
        )

    def __str__(self) -> str:
        return self.isoformat(sep=" ")

    def __repr__(self) -> str:
        args: tuple[int, ...] = (self._year, self._month, self._day, self._hour, self._minute)
        if self._microsecond:
            args += (self._second, self._microsecond)
        elif self._second:
            args += (self._second,)
        parts = ", ".join(str(a) for a in args)
        if self._tzinfo is not None:
            parts += f", tzinfo={self._tzinfo!r}"
        if self._fold:
            parts += f", fold={self._fold}"
        return f"bikram_sambat_date.datetime({parts})"

    def __eq__(self, other: object) -> bool:
        if isinstance(other, datetime):
            try:
                return self.to_datetime_datetime() == other.to_datetime_datetime()
            except TypeError:
                return False
        return NotImplemented

    def __lt__(self, other: object) -> bool:
        if isinstance(other, datetime):
            return self.to_datetime_datetime() < other.to_datetime_datetime()
        return NotImplemented

    def __le__(self, other: object) -> bool:
        if isinstance(other, datetime):
            return self.to_datetime_datetime() <= other.to_datetime_datetime()
        return NotImplemented

    def __gt__(self, other: object) -> bool:
        if isinstance(other, datetime):
            return self.to_datetime_datetime() > other.to_datetime_datetime()
        return NotImplemented

    def __ge__(self, other: object) -> bool:
        if isinstance(other, datetime):
            return self.to_datetime_datetime() >= other.to_datetime_datetime()
        return NotImplemented

    def __hash__(self) -> int:
        if self._hashcode == -1:
            self._hashcode = hash(self.to_datetime_datetime())
        return self._hashcode

    def __add__(self, other: object) -> datetime:
        if isinstance(other, _dt.timedelta):
            return datetime.from_datetime_datetime(self.to_datetime_datetime() + other)
        return NotImplemented

    __radd__ = __add__

    def __sub__(self, other: object):
        if isinstance(other, _dt.timedelta):
            return datetime.from_datetime_datetime(self.to_datetime_datetime() - other)
        if isinstance(other, datetime):
            return self.to_datetime_datetime() - other.to_datetime_datetime()
        return NotImplemented


datetime.min = datetime(MINYEAR, 1, 1)
datetime.max = datetime(MAXYEAR, 12, BS_MONTH_DAYS[MAXYEAR][11], 23, 59, 59, 999_999)
