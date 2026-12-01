"""Inventory filtering and aggregation."""

from collections.abc import Iterable
from decimal import Decimal

from kzp_lab06.models import SparePart


def _validate_threshold(threshold: int) -> None:
    if isinstance(threshold, bool) or not isinstance(threshold, int):
        raise TypeError("поріг має бути цілим числом")
    if threshold < 0:
        raise ValueError("поріг не може бути від'ємним")


def filter_low_stock(
    parts: Iterable[SparePart], threshold: int = 10
) -> list[SparePart]:
    """Select parts whose quantity is strictly below the threshold."""
    _validate_threshold(threshold)
    return [part for part in parts if part.quantity < threshold]


def inventory_value_by_manufacturer(
    parts: Iterable[SparePart],
) -> dict[str, Decimal]:
    """Sum quantity times unit price for each manufacturer."""
    totals: dict[str, Decimal] = {}
    for part in parts:
        totals[part.manufacturer] = (
            totals.get(part.manufacturer, Decimal("0")) + part.stock_value
        )
    return totals


def unique_manufacturers(parts: Iterable[SparePart]) -> set[str]:
    """Return the set of distinct manufacturers."""
    return {part.manufacturer for part in parts}
