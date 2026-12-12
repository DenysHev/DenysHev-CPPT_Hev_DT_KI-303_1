"""CSV loading and conversion to spare-part objects."""

import csv
import re
from decimal import Decimal, InvalidOperation
from pathlib import Path

from kzp_lab07.errors import DataError
from kzp_lab07.models import OriginalPart, Part, ReplacementPart

EXPECTED_COLUMNS = ("article", "name", "quantity", "price", "manufacturer")


def _classify_part(article: str) -> type[Part]:
    """Classify explicit O-/R- codes; retain a stable rule for legacy A-* data."""
    prefix = article.upper().split("-", maxsplit=1)[0]
    if prefix == "O":
        return OriginalPart
    if prefix == "R":
        return ReplacementPart

    digits = re.search(r"\d+", article)
    if digits is not None:
        return OriginalPart if int(digits.group()) % 2 else ReplacementPart
    return OriginalPart


def _parse_row(row: dict[str, str | None], row_number: int) -> Part:
    """Validate one CSV row and build the matching object subtype."""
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

    part_type = _classify_part(article)
    return part_type(article, name, quantity, price, manufacturer)


def load_parts(path: str | Path) -> list[Part]:
    """Load a UTF-8 CSV file and convert every row to a validated Part."""
    csv_path = Path(path)
    parts: list[Part] = []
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
