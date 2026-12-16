# Учебная виртуальная машина — этап 1

На первом этапе реализован разбор программы на YAML и перевод команд в
промежуточное представление (IR). Машинные байты пока не формируются:
кодирование команд и создание бинарного файла относятся ко второму этапу.

## Что реализовано

- YAML-язык для четырёх команд: `load_const`, `read`, `write`, `max`.
- Проверка обязательных полей, неизвестных полей и типов значений.
- Проверка диапазонов номеров регистров, констант и смещений.
- Перевод параметров команд в поля `A`, `B`, `C`, `D` согласно спецификации.
- Тестовый режим, который выводит IR на экран.
- Обычный режим, который сохраняет IR в JSON.
- Автоматические тесты на примерах спецификации и ошибочных входных данных.

## Требования

- Python 3.10 или новее.
- Пакеты из `requirements.txt`.

## Установка

Откройте терминал в корневой папке проекта и выполните:

```bash
python -m venv .venv
```

Windows:

```powershell
.venv\Scripts\activate
```

Linux или macOS:

```bash
source .venv/bin/activate
```

Затем установите зависимости:

```bash
python -m pip install -r requirements.txt
```

## Запуск тестового примера

Windows:

```powershell
run.bat
```

Linux или macOS:

```bash
./run.sh
```

Либо вручную:

```bash
python -m src.assembler examples/all_commands.yaml --test
```

В тестовом режиме ассемблер выводит название команды и значения её полей
`A`, `B`, `C`, `D`. Для неиспользуемого поля `D` выводится тире.

## Сохранение промежуточного представления

```bash
python -m src.assembler examples/all_commands.yaml
```

По умолчанию результат записывается в `output/program.ir.json`.
Можно указать другой путь:

```bash
python -m src.assembler examples/all_commands.yaml -o output/my_program.json
```

## Формат YAML

Программа содержит корневое поле `program`, внутри которого расположен
список команд. Названия полей выбраны так, чтобы было понятно назначение
каждого регистра и параметра.

```yaml
program:
  - command: load_const
    register: 11
    value: 311

  - command: read
    base_register: 14
    offset: 53
    destination_register: 36

  - command: write
    source_register: 12
    base_register: 56
    offset: 484

  - command: max
    target_register: 57
    address_register: 8
```

### Поддерживаемые команды

| Команда | Поля YAML | Поля IR |
|---|---|---|
| `load_const` | `register`, `value` | `A=3`, `B=register`, `C=value` |
| `read` | `base_register`, `offset`, `destination_register` | `A=0`, `B=base_register`, `C=offset`, `D=destination_register` |
| `write` | `source_register`, `base_register`, `offset` | `A=5`, `B=source_register`, `C=offset`, `D=base_register` |
| `max` | `target_register`, `address_register` | `A=7`, `B=target_register`, `C=address_register` |

## Диапазоны значений и принятые допущения

- Номер регистра: от `0` до `63`.
- `load_const.value`: знаковое 22-битное значение от `-2097152` до
  `2097151`. Знаковая интерпретация выбрана для поддержки отрицательных
  констант; в спецификации явно не указана знаковость этого поля.
- `read.offset` и `write.offset`: беззнаковое 12-битное смещение от `0`
  до `4095`. Спецификация задаёт ширину поля, но явно не уточняет знаковость.
- Все целочисленные параметры должны быть целыми числами YAML. Значения
  `true` и `false` не принимаются как числа.

Если преподаватель уточнит знаковость поля или допустимость отрицательного
смещения, диапазон можно будет согласовать с его трактовкой спецификации.

## Запуск автоматических тестов

```bash
python -m pytest
```

Тесты проверяют четыре контрольные команды из задания, граничные значения,
ошибочные регистры, неверные смещения, неизвестные и пропущенные поля,
а также работу CLI.

## Структура проекта

```text
uvm_stage1/
├── README.md
├── .gitignore
├── requirements.txt
├── run.bat
├── run.sh
├── examples/
│   └── all_commands.yaml
├── output/
│   └── .gitkeep
├── src/
│   ├── __init__.py
│   ├── assembler.py
│   ├── errors.py
│   ├── formatter.py
│   ├── ir.py
│   └── parser.py
└── tests/
    ├── test_cli.py
    └── test_parser.py
```

## Git

Для первого коммита после проверки можно использовать сообщение:

```bash
git add README.md .gitignore requirements.txt run.bat run.sh src tests examples
git commit -m "feat(assembler): translate YAML commands to IR"
```

В следующих этапах новые возможности будут добавляться отдельными коммитами
с краткими областями и описанием изменений.
