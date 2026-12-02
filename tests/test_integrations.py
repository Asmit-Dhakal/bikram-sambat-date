"""Tests for optional Pydantic, SQLAlchemy, Django, DRF, pandas, and Polars integrations."""

from __future__ import annotations

import datetime as dt
import json
from typing import Any

import pytest

import bikram_sambat_date as bs
from bikram_sambat_date import NPT, date, datetime


def test_pydantic_v2_integration() -> None:
    pydantic = pytest.importorskip("pydantic")
    from bikram_sambat_date.integrations.pydantic import (
        BSDate,
        BSDateFromAD,
        BSDatetime,
    )

    class Invoice(pydantic.BaseModel):
        issued_on: BSDate
        created_at: BSDatetime
        ad_converted: BSDateFromAD

    inv = Invoice(
        issued_on="2083-03-32",
        created_at="2083-08-17T14:30:00+05:45",
        ad_converted=dt.date(2026, 12, 2),
    )
    assert inv.issued_on == date(2083, 3, 32)
    assert inv.created_at == datetime(2083, 8, 17, 14, 30, 0, tzinfo=NPT)
    assert inv.ad_converted == date(2083, 8, 17)

    dumped = json.loads(inv.model_dump_json())
    assert dumped == {
        "issued_on": "2083-03-32",
        "created_at": "2083-08-17T14:30:00+05:45",
        "ad_converted": "2083-08-17",
    }

    reloaded = Invoice.model_validate_json(inv.model_dump_json())
    assert reloaded == inv

    schema = Invoice.model_json_schema()
    assert schema["properties"]["issued_on"] == {"format": "date", "title": "Issued On", "type": "string"}
    assert schema["properties"]["created_at"] == {
        "format": "date-time",
        "title": "Created At",
        "type": "string",
    }

    # Reject raw Gregorian datetime.date / datetime.datetime on strict BSDate / BSDatetime
    with pytest.raises(pydantic.ValidationError):
        Invoice(
            issued_on=dt.date(2026, 12, 2),
            created_at=datetime(2083, 8, 17, 14, 30),
            ad_converted="2083-08-17",
        )
    with pytest.raises(pydantic.ValidationError):
        Invoice(
            issued_on=datetime(2083, 8, 17, 14, 30),
            created_at=dt.datetime(2026, 12, 2, 14, 30),
            ad_converted="2083-08-17",
        )


def test_sqlalchemy_integration() -> None:
    sa = pytest.importorskip("sqlalchemy")
    from sqlalchemy.orm import DeclarativeBase, Session, mapped_column

    from bikram_sambat_date.integrations.sqlalchemy import BSDatetimeType, BSDateType

    class Base(DeclarativeBase):
        pass

    class LedgerEntry(Base):
        __tablename__ = "ledger_entries"

        id = mapped_column(sa.Integer, primary_key=True)
        entry_date = mapped_column(BSDateType(), nullable=False)
        created_at = mapped_column(BSDatetimeType(), nullable=False)
        created_tz = mapped_column(BSDatetimeType(timezone=True), nullable=True)

    engine = sa.create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        session.add_all(
            [
                LedgerEntry(
                    entry_date=date(2083, 8, 17),
                    created_at=datetime(2083, 8, 17, 14, 30, 0),
                    created_tz=datetime(2083, 8, 17, 14, 30, 0, tzinfo=NPT),
                ),
                LedgerEntry(
                    entry_date="2083-03-32",
                    created_at="2083-03-32T09:15:00",
                    created_tz=None,
                ),
            ]
        )
        session.commit()

    with Session(engine) as session:
        rows = session.scalars(
            sa.select(LedgerEntry)
            .where(LedgerEntry.entry_date >= date(2083, 8, 1))
            .order_by(LedgerEntry.entry_date)
        ).all()
        assert len(rows) == 1
        row = rows[0]
        assert type(row.entry_date) is date
        assert row.entry_date == date(2083, 8, 17)
        assert type(row.created_at) is datetime
        assert row.created_at == datetime(2083, 8, 17, 14, 30, 0)
        assert row.created_tz == datetime(2083, 8, 17, 14, 30, 0, tzinfo=NPT)

        all_rows = session.scalars(sa.select(LedgerEntry).order_by(LedgerEntry.entry_date)).all()
        assert [r.entry_date for r in all_rows] == [date(2083, 3, 32), date(2083, 8, 17)]
        assert all_rows[0].created_tz is None


def _ensure_django_setup() -> Any:
    django = pytest.importorskip("django")
    from django.conf import settings

    if not settings.configured:
        settings.configure(
            DATABASES={"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}},
            INSTALLED_APPS=["django.contrib.contenttypes"],
            USE_TZ=True,
            TIME_ZONE="Asia/Kathmandu",
        )
        django.setup()
    return django


def test_django_integration() -> None:
    _ensure_django_setup()
    from django.core.exceptions import FieldError, ValidationError
    from django.db import connection, models
    from django.test import override_settings

    from bikram_sambat_date.integrations.django import (
        BSDateField,
        BSDateFormField,
        BSDateTimeField,
        BSDateTimeFormField,
    )

    class NepaliRecord(models.Model):
        on_date = BSDateField()
        recorded_at = BSDateTimeField(null=True)

        class Meta:
            app_label = "contenttypes"

    with connection.schema_editor() as editor:
        editor.create_model(NepaliRecord)

    try:
        r1 = NepaliRecord.objects.create(
            on_date=date(2083, 3, 32),
            recorded_at=datetime(2083, 3, 32, 10, 15, tzinfo=NPT),
        )
        r2 = NepaliRecord.objects.create(
            on_date="2083-08-17",
            recorded_at="2083-08-17T14:30:00+05:45",
        )
        fetched = list(NepaliRecord.objects.filter(on_date__gte=date(2083, 8, 1)))
        assert [r.pk for r in fetched] == [r2.pk]
        assert type(fetched[0].on_date) is date
        assert fetched[0].on_date == date(2083, 8, 17)
        assert fetched[0].recorded_at == datetime(2083, 8, 17, 14, 30, tzinfo=NPT)

        # Serialization & deconstruct
        field = NepaliRecord._meta.get_field("on_date")
        assert field.value_to_string(r1) == "2083-03-32"
        _, _, _, kwargs = field.deconstruct()
        assert kwargs == {}

        # Gregorian SQL date-part lookups are explicitly rejected
        with pytest.raises(FieldError):
            list(NepaliRecord.objects.filter(on_date__year=2083))
        with pytest.raises(FieldError):
            list(NepaliRecord.objects.filter(recorded_at__month=8))

        # Custom form fields handle BS-specific dates like Ashadh 32
        form_field = field.formfield()
        assert isinstance(form_field, BSDateFormField)
        assert form_field.clean("2083-03-32") == date(2083, 3, 32)
        with pytest.raises(ValidationError):
            form_field.clean("2083-03-33")

        dt_form_field = NepaliRecord._meta.get_field("recorded_at").formfield()
        assert isinstance(dt_form_field, BSDateTimeFormField)
        assert dt_form_field.clean("2083-08-17T14:30:00") == datetime(
            2083, 8, 17, 14, 30, tzinfo=NPT
        )

        # USE_TZ=False stores naive NPT datetimes
        with override_settings(USE_TZ=False):
            r3 = NepaliRecord.objects.create(
                on_date=date(2083, 1, 1),
                recorded_at=datetime(2083, 1, 1, 8, 0, tzinfo=NPT),
            )
            r3.refresh_from_db()
            assert r3.recorded_at == datetime(2083, 1, 1, 8, 0)
            assert r3.recorded_at.tzinfo is None
    finally:
        with connection.schema_editor() as editor:
            editor.delete_model(NepaliRecord)


def test_drf_integration() -> None:
    _ensure_django_setup()
    pytest.importorskip("rest_framework")
    from rest_framework import serializers

    from bikram_sambat_date.integrations.drf import BSDateField, BSDatetimeField

    class EventSerializer(serializers.Serializer):
        event_date = BSDateField()
        event_at = BSDatetimeField()
        nepali_date = BSDateField(format="%K-%n-%D", input_formats=["%K-%n-%D", "iso-8601"])

    ser = EventSerializer(
        data={
            "event_date": "2083-08-17",
            "event_at": "2083-08-17T14:30:00+05:45",
            "nepali_date": "२०८३-०८-१७",
        }
    )
    assert ser.is_valid(), ser.errors
    assert ser.validated_data == {
        "event_date": date(2083, 8, 17),
        "event_at": datetime(2083, 8, 17, 14, 30, tzinfo=NPT),
        "nepali_date": date(2083, 8, 17),
    }

    out = EventSerializer(ser.validated_data).data
    assert out == {
        "event_date": "2083-08-17",
        "event_at": "2083-08-17T14:30:00+05:45",
        "nepali_date": "२०८३-०८-१७",
    }

    bad = EventSerializer(
        data={"event_date": "2083-02-33", "event_at": "bad", "nepali_date": "2083-08-17"}
    )
    assert not bad.is_valid()
    assert "event_date" in bad.errors
    assert "event_at" in bad.errors


def test_pandas_vectorized_integration() -> None:
    pd = pytest.importorskip("pandas")
    from bikram_sambat_date.integrations.pandas import ad_to_bs_series, bs_to_ad_series

    ad_s = pd.Series(
        [dt.date(2026, 12, 2), None, dt.date(1913, 4, 13), dt.date(2044, 4, 13)],
        index=["a", "b", "c", "d"],
        name="txn_date",
    )
    bs_iso = ad_to_bs_series(ad_s, output="iso")
    assert list(bs_iso.index) == ["a", "b", "c", "d"]
    assert bs_iso.name == "txn_date"
    assert bs_iso.iloc[0] == "2083-08-17"
    assert bs_iso.iloc[1] is None
    assert bs_iso.iloc[2] == "1970-01-01"
    assert bs_iso.iloc[3] == "2100-12-31"

    bs_struct = ad_to_bs_series(ad_s, output="struct")
    assert bs_struct.loc["a"].to_dict() == {"year": 2083, "month": 8, "day": 17}
    assert pd.isna(bs_struct.loc["b", "year"])

    roundtrip = bs_to_ad_series(bs_iso)
    assert roundtrip.iloc[0].date() == dt.date(2026, 12, 2)
    assert pd.isna(roundtrip.iloc[1])
    assert roundtrip.iloc[2].date() == dt.date(1913, 4, 13)
    assert roundtrip.iloc[3].date() == dt.date(2044, 4, 13)

    # Coerce vs raise on invalid / out-of-range values
    bad_bs = pd.Series(["2083-08-17", "2083-02-33", "not-a-date", bs.date(2083, 1, 1)])
    with pytest.raises(ValueError):
        bs_to_ad_series(bad_bs, errors="raise")
    coerced = bs_to_ad_series(bad_bs, errors="coerce")
    assert coerced.iloc[0].date() == dt.date(2026, 12, 2)
    assert pd.isna(coerced.iloc[1])
    assert pd.isna(coerced.iloc[2])
    assert coerced.iloc[3].date() == dt.date(2026, 4, 14)

    out_of_range_ad = pd.Series([dt.date(1913, 4, 12), dt.date(2026, 12, 2)])
    with pytest.raises(ValueError):
        ad_to_bs_series(out_of_range_ad, errors="raise")
    coerced_iso = ad_to_bs_series(out_of_range_ad, errors="coerce")
    assert coerced_iso.tolist() == [None, "2083-08-17"]

    # Empty series works cleanly
    empty = pd.Series([], dtype="datetime64[ns]")
    assert len(ad_to_bs_series(empty)) == 0
    assert len(bs_to_ad_series(pd.Series([], dtype="object"))) == 0


def test_polars_vectorized_integration() -> None:
    pl = pytest.importorskip("polars")
    from bikram_sambat_date.integrations.polars import ad_to_bs_series, bs_to_ad_series

    ad_s = pl.Series(
        "txn_date",
        [dt.date(2026, 12, 2), None, dt.date(1913, 4, 13), dt.date(2044, 4, 13)],
        dtype=pl.Date,
    )
    bs_iso = ad_to_bs_series(ad_s, output="iso")
    assert bs_iso.name == "txn_date"
    assert bs_iso.to_list() == ["2083-08-17", None, "1970-01-01", "2100-12-31"]

    bs_struct = ad_to_bs_series(ad_s, output="struct")
    assert bs_struct.to_list() == [
        {"year": 2083, "month": 8, "day": 17},
        {"year": None, "month": None, "day": None},
        {"year": 1970, "month": 1, "day": 1},
        {"year": 2100, "month": 12, "day": 31},
    ]

    roundtrip = bs_to_ad_series(bs_iso)
    assert roundtrip.dtype == pl.Date
    assert roundtrip.to_list() == [
        dt.date(2026, 12, 2),
        None,
        dt.date(1913, 4, 13),
        dt.date(2044, 4, 13),
    ]

    # Coerce vs raise on invalid BS / out-of-range AD
    bad_bs = pl.Series("d", ["2083-08-17", "2083-02-33", "bad"])
    with pytest.raises(ValueError):
        bs_to_ad_series(bad_bs, errors="raise")
    assert bs_to_ad_series(bad_bs, errors="coerce").to_list() == [
        dt.date(2026, 12, 2),
        None,
        None,
    ]

    out_of_range_ad = pl.Series("d", [dt.date(1913, 4, 12), dt.date(2026, 12, 2)], dtype=pl.Date)
    with pytest.raises(ValueError):
        ad_to_bs_series(out_of_range_ad, errors="raise")
    assert ad_to_bs_series(out_of_range_ad, errors="coerce").to_list() == [None, "2083-08-17"]

    # Empty series works cleanly
    empty_ad = pl.Series("empty", [], dtype=pl.Date)
    assert ad_to_bs_series(empty_ad).len() == 0
    assert bs_to_ad_series(pl.Series("empty", [], dtype=pl.String)).len() == 0
