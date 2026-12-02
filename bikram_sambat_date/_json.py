"""JSON serialization helpers for Bikram Sambat date and datetime objects."""

from __future__ import annotations

import json
from typing import Any

from ._datetime import date


def json_default(obj: object) -> str:
    """Serialize bikram_sambat_date.date/datetime to ISO 8601 string for json/orjson."""
    if isinstance(obj, date):
        return obj.isoformat()
    raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")


class BSJSONEncoder(json.JSONEncoder):
    """JSONEncoder subclass that serializes bikram_sambat_date.date and datetime."""

    def default(self, o: Any) -> Any:
        if isinstance(o, date):
            return o.isoformat()
        return super().default(o)
