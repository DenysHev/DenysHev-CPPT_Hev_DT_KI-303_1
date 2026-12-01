import io
import sys
from pathlib import Path

from kzp_lab06.cli import main

DATA_FILE = Path(__file__).parents[1] / "data" / "input.csv"


def test_cli_prints_report(capsys) -> None:
    result = main(["--input", str(DATA_FILE), "--threshold", "10"])

    captured = capsys.readouterr()
    assert result == 0
    assert "ЗВІТ ПРО СКЛАД АВТОЗАПЧАСТИН" in captured.out
    assert "Загальна вартість запасу: 28259.90 грн" in captured.out
    assert captured.err == ""


def test_cli_writes_report_to_output_file(tmp_path: Path, capsys) -> None:
    output = tmp_path / "report.txt"

    result = main(
        ["--input", str(DATA_FILE), "--output", str(output), "--threshold", "0"]
    )

    assert result == 0
    assert "Немає позицій нижче порога." in output.read_text(encoding="utf-8")
    assert capsys.readouterr().out == ""


def test_cli_reports_data_error_and_returns_nonzero(tmp_path: Path, capsys) -> None:
    result = main(["--input", str(tmp_path / "missing.csv")])

    captured = capsys.readouterr()
    assert result == 2
    assert "Помилка:" in captured.err
    assert captured.out == ""


def test_cli_uses_utf8_for_legacy_console_encodings(
    tmp_path: Path, monkeypatch
) -> None:
    stdout = io.TextIOWrapper(io.BytesIO(), encoding="cp1252")
    stderr = io.TextIOWrapper(io.BytesIO(), encoding="cp1252")
    monkeypatch.setattr(sys, "stdout", stdout)
    monkeypatch.setattr(sys, "stderr", stderr)

    assert main(["--input", str(DATA_FILE)]) == 0
    stdout.flush()
    assert "ЗВІТ ПРО СКЛАД".encode("utf-8") in stdout.buffer.getvalue()

    assert main(["--input", str(tmp_path / "missing.csv")]) == 2
    stderr.flush()
    assert "Помилка:".encode("utf-8") in stderr.buffer.getvalue()
