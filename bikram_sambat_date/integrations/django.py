"""Django model and form fields for Bikram Sambat dates and datetimes."""

from __future__ import annotations

import datetime as _dt
from typing import Any

try:
    from django import forms
    from django.conf import settings
    from django.core.exceptions import ValidationError
    from django.db import models
    from django.utils import timezone as django_tz
except ImportError as exc:  # pragma: no cover
    raise ImportError(
        "Django integration requires 'django>=4.2'. "
        "Install it with: pip install 'bikram-sambat-date[django]'"
    ) from exc

from .._datetime import date as bs_date
from .._datetime import datetime as bs_datetime
from .._timezone import NPT

_UNSUPPORTED_DATE_LOOKUPS = frozenset(
    {"year", "month", "day", "week_day", "iso_year", "iso_week_day", "quarter"}
)
_UNSUPPORTED_DATETIME_LOOKUPS = _UNSUPPORTED_DATE_LOOKUPS | frozenset({"date", "time"})


def _parse_bs_date_value(value: Any) -> bs_date | None:
    if value in (None, ""):
        return None
    if isinstance(value, bs_datetime):
        return value.date()
    if isinstance(value, bs_date):
        return value
    if isinstance(value, _dt.datetime):
        return bs_date.from_datetime_date(value.date())
    if isinstance(value, _dt.date):
        return bs_date.from_datetime_date(value)
    if isinstance(value, str):
        try:
            return bs_date.fromisoformat(value.strip())
        except ValueError as exc:
            raise ValidationError(
                "Enter a valid Bikram Sambat date in YYYY-MM-DD format.",
                code="invalid",
            ) from exc
    raise ValidationError(
        f"Cannot interpret {type(value).__name__} as a Bikram Sambat date.",
        code="invalid",
    )


def _parse_bs_datetime_value(value: Any) -> bs_datetime | None:
    if value in (None, ""):
        return None
    if isinstance(value, bs_datetime):
        return value
    if isinstance(value, bs_date):
        return bs_datetime(value.year, value.month, value.day)
    if isinstance(value, _dt.datetime):
        return bs_datetime.from_datetime_datetime(value)
    if isinstance(value, _dt.date):
        return bs_datetime(
            *bs_date.from_datetime_date(value).timetuple()[:3]
        )
    if isinstance(value, str):
        try:
            return bs_datetime.fromisoformat(value.strip())
        except ValueError as exc:
            raise ValidationError(
                "Enter a valid Bikram Sambat datetime in ISO 8601 format.",
                code="invalid",
            ) from exc
    raise ValidationError(
        f"Cannot interpret {type(value).__name__} as a Bikram Sambat datetime.",
        code="invalid",
    )


class BSDateFormField(forms.CharField):
    """Django form field accepting ISO Bikram Sambat dates (e.g. '2083-08-17')."""

    def prepare_value(self, value: Any) -> Any:
        if isinstance(value, bs_date):
            return value.isoformat()
        return super().prepare_value(value)

    def to_python(self, value: Any) -> bs_date | None:  # type: ignore[override]
        if value in self.empty_values:
            return None
        return _parse_bs_date_value(value)


class BSDateTimeFormField(forms.CharField):
    """Django form field accepting ISO Bikram Sambat datetimes."""

    def prepare_value(self, value: Any) -> Any:
        if isinstance(value, bs_datetime):
            return value.isoformat()
        return super().prepare_value(value)

    def to_python(self, value: Any) -> bs_datetime | None:  # type: ignore[override]
        if value in self.empty_values:
            return None
        parsed = _parse_bs_datetime_value(value)
        if parsed is not None and settings.USE_TZ and parsed.tzinfo is None:
            return parsed.replace(tzinfo=NPT)
        return parsed


class BSDateField(models.DateField):
    """Store BS dates as SQL DATE in Gregorian and expose bikram_sambat_date.date."""

    description = "Bikram Sambat date"

    def from_db_value(
        self,
        value: Any,
        expression: Any,
        connection: Any,
    ) -> bs_date | None:
        if value is None:
            return None
        if isinstance(value, _dt.datetime):
            return bs_date.from_datetime_date(value.date())
        if isinstance(value, _dt.date):
            return bs_date.from_datetime_date(value)
        return _parse_bs_date_value(value)

    def to_python(self, value: Any) -> bs_date | None:
        return _parse_bs_date_value(value)

    def get_prep_value(self, value: Any) -> _dt.date | None:
        bs_val = _parse_bs_date_value(value)
        if bs_val is None:
            return None
        return bs_val.to_datetime_date()

    def value_to_string(self, obj: models.Model) -> str:
        val = self.value_from_object(obj)
        return "" if val is None else val.isoformat()

    def formfield(self, **kwargs: Any) -> forms.Field | None:
        defaults: dict[str, Any] = {"form_class": BSDateFormField}
        defaults.update(kwargs)
        # Skip models.DateField.formfield to avoid passing Gregorian input_formats.
        return models.Field.formfield(self, **defaults)

    def get_lookup(self, lookup_name: str) -> Any:
        # Block SQL date-part lookups that would filter on Gregorian month/year numbers.
        if lookup_name in _UNSUPPORTED_DATE_LOOKUPS:
            return None
        return super().get_lookup(lookup_name)

    def get_transform(self, lookup_name: str) -> Any:
        if lookup_name in _UNSUPPORTED_DATE_LOOKUPS:
            return None
        return super().get_transform(lookup_name)


class BSDateTimeField(models.DateTimeField):
    """Store BS datetimes as SQL DATETIME and expose bikram_sambat_date.datetime."""

    description = "Bikram Sambat datetime"

    def _normalize_from_db(self, value: _dt.datetime) -> bs_datetime:
        if settings.USE_TZ:
            if django_tz.is_naive(value):
                value = value.replace(tzinfo=_dt.timezone.utc)
            value = value.astimezone(NPT)
        elif django_tz.is_aware(value):
            value = value.astimezone(NPT).replace(tzinfo=None)
        return bs_datetime.from_datetime_datetime(value)

    def from_db_value(
        self,
        value: Any,
        expression: Any,
        connection: Any,
    ) -> bs_datetime | None:
        if value is None:
            return None
        if isinstance(value, _dt.datetime):
            return self._normalize_from_db(value)
        return _parse_bs_datetime_value(value)

    def to_python(self, value: Any) -> bs_datetime | None:
        parsed = _parse_bs_datetime_value(value)
        if parsed is None:
            return None
        if settings.USE_TZ and parsed.tzinfo is None:
            return parsed.replace(tzinfo=NPT)
        return parsed

    def get_prep_value(self, value: Any) -> _dt.datetime | None:
        bs_val = _parse_bs_datetime_value(value)
        if bs_val is None:
            return None
        ad_dt = bs_val.to_datetime_datetime()
        if settings.USE_TZ:
            return ad_dt.replace(tzinfo=NPT) if ad_dt.tzinfo is None else ad_dt
        if ad_dt.tzinfo is not None:
            return ad_dt.astimezone(NPT).replace(tzinfo=None)
        return ad_dt

    def value_to_string(self, obj: models.Model) -> str:
        val = self.value_from_object(obj)
        return "" if val is None else val.isoformat()

    def formfield(self, **kwargs: Any) -> forms.Field | None:
        defaults: dict[str, Any] = {"form_class": BSDateTimeFormField}
        defaults.update(kwargs)
        return models.Field.formfield(self, **defaults)

    def get_lookup(self, lookup_name: str) -> Any:
        if lookup_name in _UNSUPPORTED_DATETIME_LOOKUPS:
            return None
        return super().get_lookup(lookup_name)

    def get_transform(self, lookup_name: str) -> Any:
        if lookup_name in _UNSUPPORTED_DATETIME_LOOKUPS:
            return None
        return super().get_transform(lookup_name)


__all__ = (
    "BSDateField",
    "BSDateFormField",
    "BSDateTimeField",
    "BSDateTimeFormField",
)
