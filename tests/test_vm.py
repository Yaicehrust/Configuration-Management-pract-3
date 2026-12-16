"""Небольшие проверки памяти и исполнения виртуальной машины."""

import csv

import pytest

from src.codec import encode_program
from src.cpu import CPU
from src.csv_dump import dump_memory_csv
from src.errors import ExecutionError
from src.ir import Instruction
from src.memory import Memory

EXPECTED_MAX_VALUE = 65
MAX_RESULT_REGISTER = 2
MAX_RESULT_ADDRESS = 200
SIGNED_VALUE_ADDRESS = 100
EXPECTED_SIGNED_VALUE = -345


def test_memory_signed_value() -> None:
    """Проверяет запись и чтение отрицательного 32-битного значения."""
    memory = Memory(b"")
    memory.write_int32(SIGNED_VALUE_ADDRESS, EXPECTED_SIGNED_VALUE)
    assert (
        memory.read_int32(SIGNED_VALUE_ADDRESS)
        == EXPECTED_SIGNED_VALUE
    )


def test_cpu_executes_read_write_and_max() -> None:
    """Проверяет обмен с памятью и работу команды MAX."""
    program = [
        Instruction("load_const", 3, 0, 100),
        Instruction("load_const", 3, 1, 25),
        Instruction("write", 5, 1, 0, 0),
        Instruction("read", 0, 0, 0, 2),
        Instruction("load_const", 3, 3, 104),
        Instruction("load_const", 3, 4, 65),
        Instruction("write", 5, 4, 0, 3),
        Instruction("max", 7, 2, 3),
        Instruction("load_const", 3, 5, 200),
        Instruction("write", 5, 2, 0, 5),
    ]
    cpu = CPU(encode_program(program))
    cpu.run()
    assert cpu.registers[MAX_RESULT_REGISTER] == EXPECTED_MAX_VALUE
    assert (
        cpu.memory.read_int32(MAX_RESULT_ADDRESS)
        == EXPECTED_MAX_VALUE
    )


def test_cpu_rejects_truncated_command() -> None:
    """Отклоняет бинарный файл с неполной четырёхбайтовой командой."""
    cpu = CPU(bytes([3]))
    with pytest.raises(ExecutionError, match="обрезанную команду"):
        cpu.run()


def test_csv_dump_contains_selected_values(tmp_path) -> None:
    """Проверяет создание CSV-дампа заданного диапазона памяти."""
    memory = Memory(b"")
    memory.write_int32(16, 10)
    memory.write_int32(20, 20)
    path = tmp_path / "memory.csv"
    dump_memory_csv(memory, path, 16, 20)
    with path.open(encoding="utf-8", newline="") as file:
        rows = list(csv.reader(file))
    assert rows == [["address", "value"], ["16", "10"], ["20", "20"]]
