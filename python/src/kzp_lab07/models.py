"""Object model for the variant 4 spare-parts inventory."""

from dataclasses import dataclass
from decimal import Decimal
from typing import Protocol


class ValuedPart(Protocol):
    """Protocol shared by inventory objects with a polymorphic stock value."""

    @property
    def article(self) -> str:
        """Return the part article."""
        ...

    @property
    def name(self) -> str:
        """Return the part name."""
        ...

    @property
    def quantity(self) -> int:
        """Return the quantity in stock."""
        ...

    @property
    def price(self) -> Decimal:
        """Return the unit price."""
        ...

    @property
    def manufacturer(self) -> str:
        """Return the manufacturer."""
        ...

    def stock_value(self) -> Decimal:
        """Return the value of this part in stock."""
        ...


class Part:
    """Base part with validated mutable properties."""

    def __init__(
        self,
        article: str,
        name: str,
        quantity: int,
        price: Decimal,
        manufacturer: str,
    ) -> None:
        self.article = article
        self.name = name
        self.quantity = quantity
        self.price = price
        self.manufacturer = manufacturer

    @property
    def quantity(self) -> int:
        """Return the number of items in stock."""
        return self._quantity

    @quantity.setter
    def quantity(self, value: int) -> None:
        """Set a non-negative integer quantity."""
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("кількість має бути цілим числом")
        if value < 0:
            raise ValueError("кількість не може бути від'ємною")
        self._quantity = value

    @property
    def price(self) -> Decimal:
        """Return the unit price."""
        return self._price

    @price.setter
    def price(self, value: Decimal) -> None:
        """Set a finite non-negative unit price."""
        if not isinstance(value, Decimal):
            raise ValueError("ціна має бути Decimal")
        if not value.is_finite() or value < 0:
            raise ValueError("ціна має бути скінченною та невід'ємною")
        self._price = value

    def stock_value(self) -> Decimal:
        """Declare the shared stock-value operation."""
        raise NotImplementedError

    def __str__(self) -> str:
        """Return a readable part description."""
        return f"{self.article}: {self.name}, {self.quantity} шт."

    def __repr__(self) -> str:
        """Return a diagnostic object description."""
        return (
            f"{type(self).__name__}(article={self.article!r}, name={self.name!r}, "
            f"quantity={self.quantity!r}, price={self.price!r}, "
            f"manufacturer={self.manufacturer!r})"
        )

    def __eq__(self, other: object) -> bool:
        """Compare parts of the same subtype and with the same state."""
        if not isinstance(other, Part):
            return NotImplemented
        return type(self) is type(other) and self.__dict__ == other.__dict__

    def __lt__(self, other: object) -> bool:
        """Order parts by article for deterministic sorting."""
        if not isinstance(other, Part):
            return NotImplemented
        return self.article < other.article


class OriginalPart(Part):
    """Original spare part; stock value uses coefficient 1.00."""

    COEFFICIENT = Decimal("1.00")

    def stock_value(self) -> Decimal:
        """Calculate original-part stock value."""
        return self.quantity * self.price * self.COEFFICIENT


class ReplacementPart(Part):
    """Replacement spare part; stock value uses coefficient 0.95."""

    COEFFICIENT = Decimal("0.95")

    def stock_value(self) -> Decimal:
        """Calculate replacement-part stock value."""
        return self.quantity * self.price * self.COEFFICIENT


@dataclass(frozen=True, slots=True)
class InventorySummary:
    """Immutable summary of the object-based inventory model."""

    count: int
    total_legacy_value: Decimal
    total_stock_value: Decimal
