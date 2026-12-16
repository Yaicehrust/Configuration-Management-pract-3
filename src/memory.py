"""Единая байтовая память команд и данных виртуальной машины."""

from src.constants import (
    BYTE_ORDER,
    DEFAULT_MEMORY_SIZE,
    INT32_MAX,
    INT32_MIN,
    MEMORY_ADDRESS_MIN,
    WORD_SIZE,
)
from src.errors import ExecutionError


class Memory:
    """Хранит машинный код и значения в общей области памяти."""

    def __init__(self, program: bytes, size: int = DEFAULT_MEMORY_SIZE) -> None:
        """Создаёт память заданного размера и загружает программу с адреса 0."""
        if len(program) > size:
            raise ExecutionError("Бинарная программа больше доступной памяти")
        self._data = bytearray(size)
        self._data[: len(program)] = program

    @property
    def size(self) -> int:
        """Возвращает размер памяти в байтах."""
        return len(self._data)

    def read_bytes(self, address: int, length: int) -> bytes:
        """Читает указанное количество байтов по адресу."""
        self._check_range(address, length)
        return bytes(self._data[address : address + length])

    def read_int32(self, address: int) -> int:
        """Читает знаковое 32-битное число в формате little-endian."""
        data = self.read_bytes(address, WORD_SIZE)
        return int.from_bytes(data, BYTE_ORDER, signed=True)

    def write_int32(self, address: int, value: int) -> None:
        """Записывает знаковое 32-битное число в формате little-endian."""
        _validate_int32(value)
        data = value.to_bytes(WORD_SIZE, BYTE_ORDER, signed=True)
        self._write_bytes(address, data)

    def _write_bytes(self, address: int, data: bytes) -> None:
        """Записывает байты после проверки границ памяти."""
        self._check_range(address, len(data))
        self._data[address : address + len(data)] = data

    def _check_range(self, address: int, length: int) -> None:
        """Проверяет адрес и длину обращения к памяти."""
        end = address + length
        if address < MEMORY_ADDRESS_MIN or length < MEMORY_ADDRESS_MIN:
            raise ExecutionError("Отрицательный адрес или размер чтения")
        if end > self.size:
            raise ExecutionError(
                f"Выход за границы памяти: адрес {address}, длина {length}"
            )


def _validate_int32(value: int) -> None:
    """Проверяет, что значение является знаковым 32-битным числом."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise ExecutionError("В память можно записать только целое число")
    if value < INT32_MIN or value > INT32_MAX:
        raise ExecutionError("Значение не помещается в signed 32-bit")
