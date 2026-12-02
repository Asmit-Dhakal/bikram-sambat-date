"""Nepal Standard Time (UTC+05:45) tzinfo implementation."""

from __future__ import annotations

import datetime as _dt

NEPAL_TIME_UTC_OFFSET: _dt.timedelta = _dt.timedelta(hours=5, minutes=45)
ZERO_OFFSET: _dt.timedelta = _dt.timedelta(0)


class UTC0545(_dt.tzinfo):
    """Fixed-offset tzinfo representing Nepal Standard Time (UTC+05:45)."""

    def utcoffset(self, dt: _dt.datetime | None) -> _dt.timedelta:
        return NEPAL_TIME_UTC_OFFSET

    def dst(self, dt: _dt.datetime | None) -> _dt.timedelta:
        return ZERO_OFFSET

    def tzname(self, dt: _dt.datetime | None) -> str:
        return "UTC+05:45"

    def __repr__(self) -> str:
        return "bikram_sambat_date.UTC0545()"

    def __eq__(self, other: object) -> bool:
        return isinstance(other, UTC0545)

    def __hash__(self) -> int:
        return hash(NEPAL_TIME_UTC_OFFSET)


NPT: UTC0545 = UTC0545()
