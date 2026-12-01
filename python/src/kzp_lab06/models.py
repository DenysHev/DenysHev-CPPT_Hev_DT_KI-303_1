"""Typed data structures used by the inventory application."""

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class SparePart:
    """One validated spare-part row."""

    article: str
    name: str
    quantity: int
    price: Decimal
    manufacturer: str

    @property
    def stock_value(self) -> Decimal:
        """Return the total value of this part currently in stock."""
        return self.price * self.quantity
