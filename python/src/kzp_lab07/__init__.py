"""Object-oriented spare-parts inventory analysis for laboratory work 7."""

from kzp_lab07.analysis import (
    inventory_summary,
    inventory_value_by_manufacturer,
)
from kzp_lab07.errors import DataError
from kzp_lab07.loader import load_parts
from kzp_lab07.models import (
    InventorySummary,
    OriginalPart,
    Part,
    ReplacementPart,
)
from kzp_lab07.reporting import format_report, write_report

__all__ = [
    "DataError",
    "InventorySummary",
    "OriginalPart",
    "Part",
    "ReplacementPart",
    "format_report",
    "inventory_summary",
    "inventory_value_by_manufacturer",
    "load_parts",
    "write_report",
]
