# Лабораторна робота №6 — варіант 4

Python-пакет аналізує CSV-склад автозапчастин. Для кожної позиції він
визначає дефіцит за порогом кількості, рахує вартість запасу за виробником,
знаходить унікальних виробників і формує текстовий звіт.

## Структура пакета

| Модуль | Призначення |
|---|---|
| `loader` | Читає CSV і перевіряє заголовки, рядки та значення. |
| `models` | Типізований запис запчастини й точна вартість залишку. |
| `analysis` | Відбір за порогом, агрегація за виробником, унікальні виробники. |
| `reporting` | Детерміноване форматування та UTF-8 запис звіту. |
| `errors` | Помилка даних із номером рядка. |
| `cli` / `__main__` | Аргументи командного рядка та запуск пакета. |

## Запуск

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
python -m venv .wheel-venv
.wheel-venv/bin/python -m pip install dist/*.whl
.wheel-venv/bin/python -m kzp_lab06 --input data/input.csv --threshold 10
python -m kzp_lab06 --input data/input.csv --threshold 10 --output /tmp/inventory-report.txt
```

У Windows активуйте середовище командою `.venv\Scripts\activate`; для
збирання й перевірки wheel створіть окреме середовище командою
`python -m venv .wheel-venv`, а потім виконайте
`.wheel-venv\Scripts\python.exe -m pip install (Get-ChildItem dist\*.whl).FullName`.
Зафіксовані версії інструментів і build-залежностей наведені в
`requirements-dev.txt`; `--no-isolation` використовує їх для збірки wheel.
Встановлення пакета додає команду `lab6-inventory`; її аргументи ті самі,
що й у `python -m kzp_lab06`. `--help` показує всі доступні параметри.
CLI налаштовує stdout і stderr на UTF-8, щоб українські звіти й повідомлення
про помилки коректно виводилися і в Windows-консолі.

Поріг за замовчуванням — 10 одиниць. Позиція є дефіцитною, коли її кількість
строго менша за поріг; кількість, рівна порогу, не потрапляє до списку
дефіциту. Грошові обчислення використовують `Decimal`.

## Формат CSV

Файл має бути у UTF-8 з заголовком і стовпцями у такому порядку:

```text
article,name,quantity,price,manufacturer
```

CSV читається через `csv.DictReader` із `newline=""`. Коми та лапки у назвах
мають відповідати стандартному CSV-екрануванню. Кількість — ціле
невід'ємне число, ціна — скінченне невід'ємне десяткове число. Помилка
формату чи значення містить номер CSV-рядка.

Зразок `data/input.csv` має сім записів, повторюваних виробників, назву з
комою, граничну кількість 10 і нульову ціну. Змініть поріг на 0, щоб отримати
і перевірити звіт без дефіцитних позицій.
