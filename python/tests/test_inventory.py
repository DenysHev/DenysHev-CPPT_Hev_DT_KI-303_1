from decimal import Decimal
from pathlib import Path

import pytest

from kzp_lab06.analysis import (
    filter_low_stock,
    inventory_value_by_manufacturer,
    unique_manufacturers,
)
from kzp_lab06.errors import DataError
from kzp_lab06.loader import load_parts
from kzp_lab06.models import SparePart
from kzp_lab06.reporting import format_report, write_report

DATA_FILE = Path(__file__).parents[1] / "data" / "input.csv"


def test_loader_handles_quoted_comma_and_numeric_boundaries() -> None:
    parts = load_parts(DATA_FILE)

    assert len(parts) == 7
    assert parts[2].name == "Фільтр, преміум"
    assert parts[5].quantity == 10
    assert parts[6].price == Decimal("0.00")


def test_low_stock_is_strictly_below_threshold() -> None:
    parts = load_parts(DATA_FILE)

    low_stock = filter_low_stock(parts, threshold=10)

    assert [part.article for part in low_stock] == ["A-002", "A-003", "A-004", "A-007"]
    assert all(part.quantity < 10 for part in low_stock)
    assert filter_low_stock(parts, threshold=0) == []


def test_inventory_aggregations_and_unique_manufacturers() -> None:
    parts = load_parts(DATA_FILE)

    assert inventory_value_by_manufacturer(parts) == {
        "Bosch": Decimal("15006.00"),
        "NGK": Decimal("3203.90"),
        "Mann": Decimal("2700.00"),
        "Sachs": Decimal("7350.00"),
    }
    assert unique_manufacturers(parts) == {"Bosch", "NGK", "Mann", "Sachs"}


def test_threshold_validation() -> None:
    with pytest.raises(ValueError, match="від'ємним"):
        filter_low_stock([], threshold=-1)
    with pytest.raises(TypeError, match="цілим"):
        filter_low_stock([], threshold=1.5)


@pytest.mark.parametrize(
    ("row", "message"),
    [
        ("A-8,Filter,not-a-number,2.50,Bosch", "цілим числом"),
        ("A-8,Filter,-1,2.50,Bosch", "від'ємною"),
        ("A-8,Filter,3,NaN,Bosch", "скінченною"),
        ("A-8,,3,2.50,Bosch", "name"),
    ],
)
def test_invalid_rows_report_csv_line_number(
    tmp_path: Path, row: str, message: str
) -> None:
    csv_path = tmp_path / "invalid.csv"
    csv_path.write_text(
        "article,name,quantity,price,manufacturer\n" + row + "\n",
        encoding="utf-8",
    )

    with pytest.raises(DataError, match=rf"рядок 2: .*{message}") as error:
        load_parts(csv_path)

    assert error.value.row_number == 2


def test_invalid_header_and_wrong_column_count_are_reported(tmp_path: Path) -> None:
    wrong_header = tmp_path / "header.csv"
    wrong_header.write_text("article,name,quantity,price\n", encoding="utf-8")
    with pytest.raises(DataError, match="рядок 1: очікуваний заголовок"):
        load_parts(wrong_header)

    wrong_row = tmp_path / "row.csv"
    wrong_row.write_text(
        "article,name,quantity,price,manufacturer\nA-1,Filter,1,2.00,Bosch,extra\n",
        encoding="utf-8",
    )
    with pytest.raises(DataError, match="рядок 2"):
        load_parts(wrong_row)


def test_header_only_csv_loads_as_empty_inventory(tmp_path: Path) -> None:
    csv_path = tmp_path / "empty.csv"
    csv_path.write_text("article,name,quantity,price,manufacturer\n", encoding="utf-8")

    assert load_parts(csv_path) == []
    report = format_report(load_parts(csv_path))
    assert "Загальна вартість запасу: 0.00 грн" in report
    assert "Немає позицій нижче порога." in report


def test_malformed_csv_reports_parser_line_number(tmp_path: Path) -> None:
    csv_path = tmp_path / "malformed.csv"
    csv_path.write_text(
        'article,name,quantity,price,manufacturer\nA-1,"Filter,1,2.00,Bosch\n',
        encoding="utf-8",
    )

    with pytest.raises(DataError, match="рядок 2: помилка формату CSV"):
        load_parts(csv_path)


def test_missing_file_preserves_os_error_as_cause(tmp_path: Path) -> None:
    with pytest.raises(DataError) as error:
        load_parts(tmp_path / "missing.csv")

    assert isinstance(error.value.__cause__, OSError)


def test_empty_selection_is_explicit_in_report() -> None:
    report = format_report(load_parts(DATA_FILE), threshold=0)

    assert "Поріг дефіциту: 0 шт." in report
    assert "Немає позицій нижче порога." in report


def test_report_totals_and_manufacturer_breakdown() -> None:
    report = format_report(load_parts(DATA_FILE), threshold=10)

    assert "Загальна вартість запасу: 28259.90 грн" in report
    assert "Вартість дефіцитних позицій: 12254.00 грн" in report
    assert "- Bosch: 15006.00 грн" in report
    assert "Унікальні виробники (4): Bosch, Mann, NGK, Sachs" in report


def test_report_supports_optional_notes_and_metadata() -> None:
    report = format_report(
        [],
        0,
        "Перевірка даних",
        "Джерело локальне",
        author="студент",
    )

    assert "Примітки:\n- Перевірка даних\n- Джерело локальне" in report
    assert "Додаткова інформація:\n- author: студент" in report


def test_write_report_creates_parent_directory(tmp_path: Path) -> None:
    output = tmp_path / "nested" / "report.txt"

    write_report("Звіт\n", output)

    assert output.read_text(encoding="utf-8") == "Звіт\n"


def test_stock_value_uses_exact_decimal_arithmetic() -> None:
    part = SparePart("A-1", "Фільтр", 3, Decimal("0.10"), "Maker")

    assert part.stock_value == Decimal("0.30")
