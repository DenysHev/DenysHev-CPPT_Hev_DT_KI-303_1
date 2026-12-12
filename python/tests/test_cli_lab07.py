from pathlib import Path

from kzp_lab07.cli import main

DATA_FILE = Path(__file__).parents[1] / "data" / "input.csv"


def test_lab7_cli_success_and_error(capsys, tmp_path: Path) -> None:
    assert main(["--input", str(DATA_FILE), "--threshold", "10"]) == 0
    captured = capsys.readouterr()
    assert "ЗВІТ ПРО СКЛАД АВТОЗАПЧАСТИН" in captured.out
    assert captured.err == ""

    assert main(["--input", str(tmp_path / "missing.csv")]) == 2
    captured = capsys.readouterr()
    assert "Помилка:" in captured.err
    assert captured.out == ""
