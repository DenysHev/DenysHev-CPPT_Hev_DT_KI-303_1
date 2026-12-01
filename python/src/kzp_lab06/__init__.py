"""CSV-based spare-parts inventory analysis for laboratory work 6."""

from kzp_lab06.analysis import (
    filter_low_stock,
    inventory_value_by_manufacturer,
    unique_manufacturers,
)
from kzp_lab06.errors import DataError
from kzp_lab06.loader import load_parts
from kzp_lab06.models import SparePart
from kzp_lab06.reporting import format_report, write_report

__all__ = [
    "DataError",
    "SparePart",
    "filter_low_stock",
    "format_report",
    "inventory_value_by_manufacturer",
    "load_parts",
    "unique_manufacturers",
    "write_report",
]
