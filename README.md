# Учебная виртуальная машина (УВМ)

Проект содержит ассемблер и интерпретатор учебной виртуальной машины.
Входная программа записывается в YAML, затем ассемблер переводит её в
машинные команды, а интерпретатор выполняет их и сохраняет дамп памяти
в CSV.

## Требования и установка

- Python 3.10 или новее;
- зависимости из `requirements.txt`.

В терминале из корня проекта выполните:

```powershell
python -m pip install -r requirements.txt
```

## Быстрый запуск

На Windows запустите:

```powershell
run.bat
```

Для запуска основной программы и трёх дополнительных вариантов:

```powershell
run_all.bat
```

Linux/macOS: используйте `bash run.sh` или `bash run_all.sh`.

Результаты сохраняются в `output/`. Бинарные файлы и CSV создаются при
запуске и не добавляются в Git.

## Ручной запуск

Показать промежуточное представление и машинные байты:

```powershell
python -m src.assembler examples/all_commands.yaml --test
```

Собрать бинарный файл:

```powershell
python -m src.assembler examples/task_main.yaml -o output/task_main.bin
```

Выполнить программу и сохранить CSV-дамп:

```powershell
python -m src.interpreter output/task_main.bin --dump output/memory.csv --start 1024 --end 1104
```

`--start` и `--end` задают адреса первого и последнего значения. Конечный
адрес включается в дамп. Значения выводятся с шагом четыре байта.

### Проверка копирования массива

Файл `examples/memory_copy.yaml` проверяет копирование пяти элементов из
памяти с адреса 1024 в память с адреса 1044. Сначала программа записывает
исходные значения, затем копирует их командами `READ` и `WRITE`.

```powershell
python -m src.assembler examples/memory_copy.yaml -o output/memory_copy.bin
python -m src.interpreter output/memory_copy.bin --dump output/memory_copy.csv --start 1024 --end 1060
```

В CSV должны находиться одинаковые значения в исходной и целевой областях.
Подробный ожидаемый результат приведён в `docs/EXPECTED_RESULTS.md`.

## Формат YAML

Каждый документ содержит корневое поле `program` со списком команд.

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

| Команда | Поля YAML | Поля IR | Размер |
|---|---|---|---:|
| `load_const` | `register`, `value` | `A=3, B=register, C=value` | 4 байта |
| `read` | `base_register`, `offset`, `destination_register` | `A=0, B=base, C=offset, D=destination` | 4 байта |
| `write` | `source_register`, `base_register`, `offset` | `A=5, B=source, C=offset, D=base` | 4 байта |
| `max` | `target_register`, `address_register` | `A=7, B=target, C=address` | 2 байта |

Номера регистров лежат в диапазоне от 0 до 63. `LOAD_CONST.C` трактуется
как знаковое 22-битное число. Смещения `READ/WRITE.C` — беззнаковые
12-битные числа. Байты машинной команды записываются в little-endian.

## Память и выполнение

Память команд и данных объединена в одну область размером 65536 байт.
Бинарная программа размещается с адреса 0. Команды `READ` и `WRITE`
работают со знаковыми 32-битными значениями по байтовым адресам:

- `READ`: `R[D] = Memory[R[B] + C]`;
- `WRITE`: `Memory[R[D] + C] = R[B]`;
- `MAX`: `R[B] = max(R[B], Memory[R[C]])`.

Так как в наборе команд нет переходов и циклов, программа для десяти
элементов содержит повторяющиеся группы команд. Цикл внутри интерпретатора
лишь последовательно считывает и выполняет машинные команды.

Некоторые свойства полей и памяти не раскрыты спецификацией полностью.
Принятые трактовки записаны в `docs/TECHNICAL_DECISIONS.md`.

## Итоговая задача

`examples/task_main.yaml` и три файла `task_variant_*.yaml` выполняют
поэлементное вычисление `max(элемент, 65)` для вектора из десяти значений.
Входной массив начинается с адреса 1024, выходной — с 1064, число 65
хранится по адресу 1104. Ожидаемые результаты приведены в
`docs/EXPECTED_RESULTS.md`.

## Тесты и структура

В проекте оставлено 12 небольших автоматических тестов. Они проверяют
разбор YAML, контрольные байты, чтение/запись памяти и основной запуск.
Проверка стиля анализирует Python-файлы в `src/`, `tests/` и `scripts/`.

```powershell
python -m pytest
python scripts/check_style.py
```

Основной код находится в `src/`, примеры — в `examples/`, краткая
документация — в `docs/`.
