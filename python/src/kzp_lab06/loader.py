"""CSV loading and row-level validation."""

import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path

from kzp_lab06.errors import DataError
from kzp_lab06.models import SparePart

EXPECTED_COLUMNS = ("article", "name", "quantity", "price", "manufacturer")


def _parse_row(row: dict[str, str | None], row_number: int) -> SparePart:
    """Validate and convert one DictReader row to a SparePart."""
    for column in EXPECTED_COLUMNS:
        value = row.get(column)
        if value is None or not value.strip():
            raise DataError(f"поле '{column}' не може бути порожнім", row_number)

    article = row["article"].strip()
    name = row["name"].strip()
    manufacturer = row["manufacturer"].strip()
    try:
        quantity = int(row["quantity"].strip())
    except ValueError as exc:
        raise DataError("кількість має бути цілим числом", row_number) from exc
    if quantity < 0:
        raise DataError("кількість не може бути від'ємною", row_number)

    try:
        price = Decimal(row["price"].strip())
    except InvalidOperation as exc:
        raise DataError("ціна має бути десятковим числом", row_number) from exc
    if not price.is_finite() or price < 0:
        raise DataError("ціна має бути скінченною та невід'ємною", row_number)

    return SparePart(
        article=article,
        name=name,
        quantity=quantity,
        price=price,
        manufacturer=manufacturer,
    )


def load_parts(path: str | Path) -> list[SparePart]:
    """Load and validate parts from a UTF-8 CSV file."""
    csv_path = Path(path)
    parts: list[SparePart] = []
    reader: csv.DictReader | None = None
    try:
        with csv_path.open(encoding="utf-8", newline="") as source:
            reader = csv.DictReader(source, strict=True)
            if reader.fieldnames is None:
                raise DataError("CSV-файл не містить заголовка", 1)
            if len(reader.fieldnames) != len(set(reader.fieldnames)):
                raise DataError("заголовок містить повторювані стовпці", 1)
            if tuple(reader.fieldnames) != EXPECTED_COLUMNS:
                expected = ", ".join(EXPECTED_COLUMNS)
                raise DataError(f"очікуваний заголовок: {expected}", 1)

            for row in reader:
                row_number = reader.line_num
                if None in row:
                    raise DataError("у рядку більше полів, ніж у заголовку", row_number)
                if any(value is None for value in row.values()):
                    raise DataError("у рядку менше полів, ніж у заголовку", row_number)
                parts.append(_parse_row(row, row_number))
    except DataError:
        raise
    except csv.Error as exc:
        row_number = max(reader.line_num + 1, 1) if reader is not None else None
        raise DataError(f"помилка формату CSV: {exc}", row_number) from exc
    except (OSError, UnicodeError) as exc:
        raise DataError(f"не вдалося прочитати '{csv_path}': {exc}") from exc

    return parts
