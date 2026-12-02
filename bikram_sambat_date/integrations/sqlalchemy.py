"""SQLAlchemy 2.0 TypeDecorator implementations for Bikram Sambat dates."""

from __future__ import annotations

import datetime as _dt

try:
    import sqlalchemy as sa
    from sqlalchemy.engine import Dialect
    from sqlalchemy.types import TypeDecorator
except ImportError as exc:  # pragma: no cover
    raise ImportError(
        "SQLAlchemy integration requires 'sqlalchemy>=2.0'. "
        "Install it with: pip install 'bikram-sambat-date[sqlalchemy]'"
    ) from exc

from .._datetime import date as bs_date
from .._datetime import datetime as bs_datetime
from .._timezone import NPT


class BSDateType(TypeDecorator[bs_date]):
    """Store Bikram Sambat dates as Gregorian SQL DATE and expose bs.date in Python."""

    impl = sa.Date
    cache_ok = True

    def process_bind_param(
        self,
        value: bs_date | str | None,
        dialect: Dialect,
    ) -> _dt.date | None:
        if value is None:
            return None
        if isinstance(value, str):
            value = bs_date.fromisoformat(value)
        elif isinstance(value, bs_datetime):
            raise TypeError("BSDateType expects bikram_sambat_date.date, not datetime")
        elif not isinstance(value, bs_date):
            raise TypeError(
                f"BSDateType expects bikram_sambat_date.date or ISO string, got {type(value).__name__}"
            )
        return value.to_datetime_date()

    def process_result_value(
        self,
        value: _dt.date | None,
        dialect: Dialect,
    ) -> bs_date | None:
        if value is None:
            return None
        return bs_date.from_datetime_date(value)


class BSDatetimeType(TypeDecorator[bs_datetime]):
    """Store Bikram Sambat datetimes as Gregorian SQL DATETIME and expose bs.datetime."""

    impl = sa.DateTime
    cache_ok = True

    def __init__(self, timezone: bool = False) -> None:
        super().__init__(timezone=timezone)

    def _uses_timezone(self) -> bool:
        return bool(getattr(self.impl, "timezone", False))

    def process_bind_param(
        self,
        value: bs_datetime | str | None,
        dialect: Dialect,
    ) -> _dt.datetime | None:
        if value is None:
            return None
        if isinstance(value, str):
            value = bs_datetime.fromisoformat(value)
        elif not isinstance(value, bs_datetime):
            raise TypeError(
                "BSDatetimeType expects bikram_sambat_date.datetime or ISO string, "
                f"got {type(value).__name__}"
            )
        ad_dt = value.to_datetime_datetime()
        if self._uses_timezone():
            return ad_dt.replace(tzinfo=NPT) if ad_dt.tzinfo is None else ad_dt
        if ad_dt.tzinfo is not None:
            return ad_dt.astimezone(NPT).replace(tzinfo=None)
        return ad_dt

    def process_result_value(
        self,
        value: _dt.datetime | None,
        dialect: Dialect,
    ) -> bs_datetime | None:
        if value is None:
            return None
        if self._uses_timezone():
            if value.tzinfo is None:
                value = value.replace(tzinfo=NPT)
            else:
                value = value.astimezone(NPT)
        return bs_datetime.from_datetime_datetime(value)


__all__ = ("BSDateType", "BSDatetimeType")
