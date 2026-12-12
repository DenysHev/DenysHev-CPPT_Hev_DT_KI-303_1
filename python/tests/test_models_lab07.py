import dataclasses
from decimal import Decimal

import pytest

from kzp_lab07.analysis import best_part, inventory_summary
from kzp_lab07.models import InventorySummary, OriginalPart, ReplacementPart


def test_quantity_property_rejects_invalid_values() -> None:
    part = OriginalPart("O-1", "Фільтр", 3, Decimal("10.00"), "Bosch")

    part.quantity = 0
    assert part.quantity == 0
    with pytest.raises(ValueError, match="від'ємною"):
        part.quantity = -1
    with pytest.raises(ValueError, match="цілим"):
        part.quantity = 1.5  # type: ignore[assignment]


def test_price_property_rejects_invalid_values() -> None:
    part = ReplacementPart("R-1", "Свічка", 3, Decimal("10.00"), "NGK")

    with pytest.raises(ValueError, match="невід'ємною"):
        part.price = Decimal("-0.01")
    with pytest.raises(ValueError, match="Decimal"):
        part.price = 10  # type: ignore[assignment]


def test_subtypes_use_different_coefficients() -> None:
    original = OriginalPart("O-1", "Фільтр", 10, Decimal("20.00"), "Bosch")
    replacement = ReplacementPart("R-1", "Фільтр", 10, Decimal("20.00"), "Bosch")

    assert original.stock_value() == Decimal("200.00")
    assert replacement.stock_value() == Decimal("190.00")
    assert original.stock_value() != replacement.stock_value()


def test_summary_is_frozen_and_compares_by_value() -> None:
    first = InventorySummary(2, Decimal("30.00"), Decimal("29.50"))
    second = InventorySummary(2, Decimal("30.00"), Decimal("29.50"))

    assert first == second
    with pytest.raises(dataclasses.FrozenInstanceError):
        first.count = 3


def test_str_repr_and_equality() -> None:
    first = OriginalPart("O-1", "Фільтр", 3, Decimal("10.00"), "Bosch")
    duplicate = OriginalPart("O-1", "Фільтр", 3, Decimal("10.00"), "Bosch")
    different = ReplacementPart("O-1", "Фільтр", 3, Decimal("10.00"), "Bosch")

    assert first == duplicate
    assert first != different
    assert str(first) == "O-1: Фільтр, 3 шт."
    assert "OriginalPart" in repr(first)
    assert first < OriginalPart("O-2", "Інше", 1, Decimal("1"), "Bosch")


def test_protocol_operations_need_no_concrete_type_check() -> None:
    original = OriginalPart("O-1", "Фільтр", 2, Decimal("100"), "Bosch")
    replacement = ReplacementPart("R-1", "Свічка", 5, Decimal("50"), "NGK")

    assert best_part([original, replacement]) is replacement
    summary = inventory_summary([original, replacement])
    assert summary.count == 2
    assert summary.total_legacy_value == Decimal("450")
    assert summary.total_stock_value == Decimal("437.5")
