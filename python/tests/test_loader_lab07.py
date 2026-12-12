from decimal import Decimal
from pathlib import Path

import pytest

from kzp_lab07.errors import DataError
from kzp_lab07.loader import load_parts
from kzp_lab07.models import OriginalPart, ReplacementPart
from kzp_lab07.reporting import format_report


def test_loader_returns_both_subtypes_and_preserves_legacy_header(
    tmp_path: Path,
) -> None:
    csv_path = tmp_path / "parts.csv"
    csv_path.write_text(
        "article,name,quantity,price,manufacturer\n"
        "O-1,Фільтр,3,10.50,Bosch\n"
        "R-1,Свічка,0,0.00,NGK\n",
        encoding="utf-8",
    )

    parts = load_parts(csv_path)

    assert isinstance(parts[0], OriginalPart)
    assert isinstance(parts[1], ReplacementPart)
    assert parts[0].price == Decimal("10.50")


def test_duplicate_value_is_detected_by_equality(tmp_path: Path) -> None:
    csv_path = tmp_path / "duplicate.csv"
    csv_path.write_text(
        "article,name,quantity,price,manufacturer\n"
        "O-1,Фільтр,3,10.50,Bosch\n"
        "O-1,Фільтр,3,10.50,Bosch\n",
        encoding="utf-8",
    )

    parts = load_parts(csv_path)
    assert parts[0] == parts[1]
    assert len(parts) == 2


def test_bad_row_has_csv_line_number(tmp_path: Path) -> None:
    csv_path = tmp_path / "bad.csv"
    csv_path.write_text(
        "article,name,quantity,price,manufacturer\nO-1,Фільтр,-1,10.50,Bosch\n",
        encoding="utf-8",
    )

    with pytest.raises(DataError, match=r"рядок 2: .*від'ємною") as error:
        load_parts(csv_path)
    assert error.value.row_number == 2


def test_empty_input_produces_explicit_report(tmp_path: Path) -> None:
    csv_path = tmp_path / "empty.csv"
    csv_path.write_text(
        "article,name,quantity,price,manufacturer\n",
        encoding="utf-8",
    )

    report = format_report(load_parts(csv_path))
    assert "Загальна вартість запасу: 0.00 грн" in report
    assert "- Немає позицій нижче порога." in report
