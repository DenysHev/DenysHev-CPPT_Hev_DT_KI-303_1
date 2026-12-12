"""Analysis functions operating through the Part protocol."""

from collections.abc import Iterable
from decimal import Decimal

from kzp_lab07.models import InventorySummary, ValuedPart


def filter_low_stock(
    parts: Iterable[ValuedPart], threshold: int = 10
) -> list[ValuedPart]:
    """Select valued parts whose quantity is below a threshold."""
    if isinstance(threshold, bool) or not isinstance(threshold, int):
        raise TypeError("поріг має бути цілим числом")
    if threshold < 0:
        raise ValueError("поріг не може бути від'ємним")
    return [part for part in parts if part.quantity < threshold]


def inventory_value_by_manufacturer(
    parts: Iterable[ValuedPart],
) -> dict[str, Decimal]:
    """Sum legacy quantity-times-price values for report compatibility."""
    totals: dict[str, Decimal] = {}
    for part in parts:
        manufacturer = getattr(part, "manufacturer")
        legacy_value = getattr(part, "quantity") * getattr(part, "price")
        totals[manufacturer] = totals.get(manufacturer, Decimal("0")) + legacy_value
    return totals


def inventory_summary(parts: Iterable[ValuedPart]) -> InventorySummary:
    """Build an immutable summary for object-based calculations."""
    inventory = list(parts)
    total_legacy = sum(
        (getattr(part, "quantity") * getattr(part, "price") for part in inventory),
        start=Decimal("0"),
    )
    total_stock = sum(
        (part.stock_value() for part in inventory),
        start=Decimal("0"),
    )
    return InventorySummary(len(inventory), total_legacy, total_stock)


def best_part(parts: Iterable[ValuedPart]) -> ValuedPart | None:
    """Return the highest-valued part without checking concrete subtypes."""
    return max(parts, key=lambda part: part.stock_value(), default=None)
