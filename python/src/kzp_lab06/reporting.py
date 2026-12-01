"""Human-readable inventory report formatting and output."""

from collections.abc import Iterable
from decimal import Decimal
from pathlib import Path

from kzp_lab06.analysis import (
    filter_low_stock,
    inventory_value_by_manufacturer,
    unique_manufacturers,
)
from kzp_lab06.errors import DataError
from kzp_lab06.models import SparePart


def format_report(
    parts: Iterable[SparePart],
    threshold: int = 10,
    *notes: str,
    **metadata: str,
) -> str:
    """Build a deterministic report for inventory records."""
    inventory = list(parts)
    low_stock = filter_low_stock(inventory, threshold)
    values = inventory_value_by_manufacturer(inventory)
    manufacturers = unique_manufacturers(inventory)
    inventory_total = sum((part.stock_value for part in inventory), start=Decimal("0"))
    shortage_total = sum((part.stock_value for part in low_stock), start=Decimal("0"))

    lines = [
        "ЗВІТ ПРО СКЛАД АВТОЗАПЧАСТИН",
        f"Поріг дефіциту: {threshold} шт. (кількість < порога)",
        "",
        "Дефіцитні позиції:",
    ]
    if low_stock:
        lines.extend(
            f"- {part.article} | {part.name} | {part.quantity} шт. | "
            f"{part.price:.2f} грн/шт. | {part.manufacturer}"
            for part in low_stock
        )
    else:
        lines.append("- Немає позицій нижче порога.")

    lines.extend(
        [
            "",
            f"Загальна вартість запасу: {inventory_total:.2f} грн",
            f"Вартість дефіцитних позицій: {shortage_total:.2f} грн",
            "",
            "Вартість запасу за виробником:",
        ]
    )
    if values:
        lines.extend(
            f"- {manufacturer}: {values[manufacturer]:.2f} грн"
            for manufacturer in sorted(values)
        )
    else:
        lines.append("- Немає даних.")

    ordered_manufacturers = sorted(manufacturers)
    lines.extend(
        [
            "",
            f"Унікальні виробники ({len(manufacturers)}): "
            + (", ".join(ordered_manufacturers) if manufacturers else "немає"),
        ]
    )
    if notes:
        lines.extend(["", "Примітки:", *(f"- {note}" for note in notes)])
    if metadata:
        lines.extend(
            [
                "",
                "Додаткова інформація:",
                *(f"- {label}: {metadata[label]}" for label in sorted(metadata)),
            ]
        )
    return "\n".join(lines) + "\n"


def write_report(report: str, path: str | Path) -> None:
    """Write a report as UTF-8, creating parent directories when needed."""
    report_path = Path(path)
    try:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        with report_path.open("w", encoding="utf-8", newline="\n") as destination:
            destination.write(report)
    except OSError as exc:
        raise DataError(f"не вдалося записати звіт '{report_path}': {exc}") from exc
