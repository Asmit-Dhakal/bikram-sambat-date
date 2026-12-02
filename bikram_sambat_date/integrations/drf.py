"""Django REST Framework serializer fields for Bikram Sambat dates."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

try:
    from rest_framework import serializers
except ImportError as exc:  # pragma: no cover
    raise ImportError(
        "DRF integration requires 'djangorestframework>=3.14'. "
        "Install it with: pip install 'bikram-sambat-date[drf]'"
    ) from exc

from .._datetime import date as bs_date
from .._datetime import datetime as bs_datetime


class _BaseBSSerializerField(serializers.Field):
    """Shared parsing and formatting logic for DRF BS date/datetime fields."""

    def __init__(
        self,
        *,
        format: str | None = None,
        input_formats: Sequence[str] | None = None,
        **kwargs: Any,
    ) -> None:
        self.format = format
        self.input_formats = tuple(input_formats) if input_formats is not None else ("iso-8601",)
        super().__init__(**kwargs)

    def _parse_string(self, raw: str, *, is_datetime: bool) -> Any:
        text = raw.strip()
        for fmt in self.input_formats:
            try:
                if fmt == "iso-8601":
                    return bs_datetime.fromisoformat(text) if is_datetime else bs_date.fromisoformat(text)
                parsed = bs_datetime.strptime(text, fmt)
                return parsed if is_datetime else parsed.date()
            except ValueError:
                continue
        kind = "datetime" if is_datetime else "date"
        raise serializers.ValidationError(f"Invalid Bikram Sambat {kind}: {raw!r}")

    def _format_value(self, value: bs_date) -> str:
        if self.format is None or self.format == "iso-8601":
            return value.isoformat()
        return value.strftime(self.format)


class BSDateField(_BaseBSSerializerField):
    """DRF serializer field for bikram_sambat_date.date."""

    def to_internal_value(self, data: Any) -> bs_date:
        if isinstance(data, bs_date) and not isinstance(data, bs_datetime):
            return data
        if isinstance(data, str):
            return self._parse_string(data, is_datetime=False)
        raise serializers.ValidationError(
            f"Expected BS date string or bikram_sambat_date.date, got {type(data).__name__}."
        )

    def to_representation(self, value: Any) -> str:
        if isinstance(value, bs_datetime):
            return self._format_value(value.date())
        if isinstance(value, bs_date):
            return self._format_value(value)
        if isinstance(value, str):
            return value
        raise TypeError(f"Expected bikram_sambat_date.date, got {type(value).__name__}")


class BSDatetimeField(_BaseBSSerializerField):
    """DRF serializer field for bikram_sambat_date.datetime."""

    def to_internal_value(self, data: Any) -> bs_datetime:
        if isinstance(data, bs_datetime):
            return data
        if isinstance(data, str):
            return self._parse_string(data, is_datetime=True)
        raise serializers.ValidationError(
            "Expected BS datetime string or bikram_sambat_date.datetime, "
            f"got {type(data).__name__}."
        )

    def to_representation(self, value: Any) -> str:
        if isinstance(value, bs_datetime):
            return self._format_value(value)
        if isinstance(value, str):
            return value
        raise TypeError(f"Expected bikram_sambat_date.datetime, got {type(value).__name__}")


__all__ = ("BSDateField", "BSDatetimeField")
