"""Human-readable inventory report formatting and output."""

from collections.abc import Iterable
from decimal import Decimal
from pathlib import Path

from kzp_lab07.analysis import (
    filter_low_stock,
    inventory_value_by_manufacturer,
)
from kzp_lab07.errors import DataError
from kzp_lab07.models import ValuedPart


def format_report(
    parts: Iterable[ValuedPart],
    threshold: int = 10,
) -> str:
    """Build the compatible deterministic inventory report."""
    inventory = list(parts)
    low_stock = filter_low_stock(inventory, threshold)
    values = inventory_value_by_manufacturer(inventory)
    manufacturers = {getattr(part, "manufacturer") for part in inventory}
    inventory_total = sum(
        (getattr(part, "quantity") * getattr(part, "price") for part in inventory),
        start=Decimal("0"),
    )
    shortage_total = sum(
        (getattr(part, "quantity") * getattr(part, "price") for part in low_stock),
        start=Decimal("0"),
    )

    lines = [
        "ЗВІТ ПРО СКЛАД АВТОЗАПЧАСТИН",
        f"Поріг дефіциту: {threshold} шт. (кількість < порога)",
        "",
        "Дефіцитні позиції:",
    ]
    if low_stock:
        lines.extend(
            f"- {getattr(part, 'article')} | {getattr(part, 'name')} | "
            f"{getattr(part, 'quantity')} шт. | "
            f"{getattr(part, 'price'):.2f} грн/шт. | "
            f"{getattr(part, 'manufacturer')}"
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

    lines.extend(
        [
            "",
            f"Унікальні виробники ({len(manufacturers)}): "
            + (", ".join(sorted(manufacturers)) if manufacturers else "немає"),
        ]
    )
    return "\n".join(lines) + "\n"


def write_report(report: str, path: str | Path) -> None:
    """Write a report with UTF-8 and a newline-determined destination."""
    report_path = Path(path)
    try:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        with report_path.open("w", encoding="utf-8", newline="\n") as destination:
            destination.write(report)
    except OSError as exc:
        raise DataError(f"не вдалося записати звіт '{report_path}': {exc}") from exc
