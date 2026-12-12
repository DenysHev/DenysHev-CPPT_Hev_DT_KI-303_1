# Лабораторна робота №7 — варіант 4

Python-пакет перетворює словникові записи лабораторної №6 на об'єктну
модель складу автозапчастин. Зберігаються варіант, CSV-поля та текстовий
формат попереднього звіту.

## Структура

| Модуль | Призначення |
|---|---|
| `models` | `Part`, `OriginalPart`, `ReplacementPart`, `ValuedPart`, frozen `InventorySummary`. |
| `loader` | Перевірка CSV і створення відповідного підтипу. |
| `analysis` | Дефіцит, підсумки та агрегації через спільний протокол. |
| `reporting` | Детермінований UTF-8 звіт у попередньому форматі. |
| `errors` | Помилка даних із номером рядка. |
| `cli` / `__main__` | Аргументи, коди виходу й точка запуску. |

## Модель

Базова сутність `Part` перевіряє кількість і ціну через `@property`.
`OriginalPart` і `ReplacementPart` реалізують різні коефіцієнти вартості:
1.00 і 0.95. `InventorySummary` є незмінним `@dataclass(frozen=True)`.
Класи реалізують `__str__`, `__repr__`, `__eq__` і впорядкування за артикулом.

## Формат CSV

Зберігається п'ять полів попередньої роботи:

```text
article,name,quantity,price,manufacturer
```

Артикул з префіксом `O-` створює `OriginalPart`, `R-` — `ReplacementPart`.
Для сумісності з даними попередньої лабораторної артикул `A-N`
класифікується за непарністю номера: непарний номер означає оригінальну
деталь, парний — замінну.

## Запуск і перевірка

Потрібен Python 3.11 або новіший.

```bash
cd python
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pip install --no-build-isolation -e .
python -m pytest
ruff check .
ruff format --check .
python -m build --wheel --no-isolation
python -m kzp_lab07 --input data/input.csv --threshold 10
python -m kzp_lab07 --input data/input.csv --threshold 10 --output /tmp/report.txt
```

Для перевірки wheel установіть його в окреме середовище:

```bash
python -m venv .wheel-venv
.wheel-venv/bin/python -m pip install dist/*.whl
.wheel-venv/bin/python -m kzp_lab07 --input data/input.csv
```

У Windows замініть шляхи `.wheel-venv/bin/python` та
`.wheel-venv/bin/pip` відповідними командами у каталозі
`.wheel-venv/Scripts`.

## Результати перевірок

Локально пройдено 32 тести pytest, перевірки Ruff lint і format, збірку wheel
та встановлення wheel в окреме середовище.

Pull Request
[#62 «[Lab 7] Об’єктна модель складу автозапчастин для лабораторної №7»](https://github.com/DenysHev/DenysHev-CPPT_Hev_DT_KI-303_1/pull/62)
об’єднано в `main-python`.

Успішний
[запуск GitHub Actions #48988025593](https://github.com/DenysHev/DenysHev-CPPT_Hev_DT_KI-303_1/actions/runs/48988025593)
перевірив Ubuntu, Windows і macOS і опублікував wheel як артефакт.
