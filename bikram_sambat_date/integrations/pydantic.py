"""Pydantic v2 annotated types for Bikram Sambat dates and datetimes."""

from __future__ import annotations

import datetime as _dt
from collections.abc import Callable
from typing import Annotated, Any

try:
    from pydantic import GetCoreSchemaHandler, GetJsonSchemaHandler
    from pydantic.json_schema import JsonSchemaValue
    from pydantic_core import CoreSchema, core_schema
except ImportError as exc:  # pragma: no cover
    raise ImportError(
        "Pydantic integration requires 'pydantic>=2.0'. "
        "Install it with: pip install 'bikram-sambat-date[pydantic]'"
    ) from exc

from .._datetime import date as bs_date
from .._datetime import datetime as bs_datetime


def _validate_bs_date(value: object) -> bs_date:
    if isinstance(value, bs_date) and not isinstance(value, bs_datetime):
        return value
    if isinstance(value, str):
        return bs_date.fromisoformat(value)
    raise ValueError(
        f"Expected bikram_sambat_date.date or ISO BS string, got {type(value).__name__}"
    )


def _validate_bs_date_from_ad(value: object) -> bs_date:
    if isinstance(value, bs_date) and not isinstance(value, bs_datetime):
        return value
    if isinstance(value, _dt.date) and not isinstance(value, _dt.datetime):
        return bs_date.from_datetime_date(value)
    if isinstance(value, str):
        return bs_date.fromisoformat(value)
    raise ValueError(
        "Expected bikram_sambat_date.date, datetime.date, or ISO BS string, "
        f"got {type(value).__name__}"
    )


def _validate_bs_datetime(value: object) -> bs_datetime:
    if isinstance(value, bs_datetime):
        return value
    if isinstance(value, str):
        return bs_datetime.fromisoformat(value)
    raise ValueError(
        "Expected bikram_sambat_date.datetime or ISO BS datetime string, "
        f"got {type(value).__name__}"
    )


def _serialize_iso(value: bs_date) -> str:
    return value.isoformat()


class _BSAnnotation:
    """Shared Pydantic v2 core/JSON schema adapter for BS types."""

    def __init__(self, validator: Callable[[Any], Any], json_format: str) -> None:
        self._validator = validator
        self._json_format = json_format

    def __get_pydantic_core_schema__(
        self,
        _source_type: Any,
        _handler: GetCoreSchemaHandler,
    ) -> CoreSchema:
        python_schema = core_schema.no_info_plain_validator_function(self._validator)
        json_schema = core_schema.no_info_after_validator_function(
            self._validator,
            core_schema.str_schema(),
        )
        return core_schema.json_or_python_schema(
            json_schema=json_schema,
            python_schema=python_schema,
            serialization=core_schema.plain_serializer_function_ser_schema(
                _serialize_iso,
                when_used="json",
            ),
        )

    def __get_pydantic_json_schema__(
        self,
        _core_schema: CoreSchema,
        _handler: GetJsonSchemaHandler,
    ) -> JsonSchemaValue:
        return {"type": "string", "format": self._json_format}


BSDate = Annotated[bs_date, _BSAnnotation(_validate_bs_date, "date")]
BSDateFromAD = Annotated[bs_date, _BSAnnotation(_validate_bs_date_from_ad, "date")]
BSDatetime = Annotated[bs_datetime, _BSAnnotation(_validate_bs_datetime, "date-time")]

__all__ = ("BSDate", "BSDateFromAD", "BSDatetime")
