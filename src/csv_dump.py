"""Сохранение выбранного диапазона памяти в CSV."""

import csv
from pathlib import Path

from src.constants import MEMORY_ADDRESS_MIN, WORD_SIZE
from src.errors import ExecutionError
from src.memory import Memory


def dump_memory_csv(
    memory: Memory, path: str | Path, start: int, end: int
) -> None:
    """Записывает 32-битные значения по адресам в CSV-файл."""
    _validate_range(start, end, memory.size)
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["address", "value"])
        for address in range(start, end + 1, WORD_SIZE):
            writer.writerow([address, memory.read_int32(address)])


def _validate_range(start: int, end: int, size: int) -> None:
    """Проверяет включительный диапазон адресов CSV-дампа."""
    if start < MEMORY_ADDRESS_MIN or end < start or end >= size:
        raise ExecutionError("Неверный диапазон адресов CSV-дампа")
    if start % WORD_SIZE or end % WORD_SIZE:
        raise ExecutionError("Адреса CSV-дампа должны быть кратны четырём")
