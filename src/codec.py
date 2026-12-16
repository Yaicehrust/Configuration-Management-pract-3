"""Кодирование команд промежуточного представления в байты."""

from src.constants import (
    B_SHIFT,
    BYTE_ORDER,
    C_SHIFT,
    D_SHIFT,
    LOAD_CONST_MASK,
    LOAD_CONST_MAX,
    LOAD_CONST_MIN,
    LOAD_CONST_SIZE,
    MAX_SIZE,
    OPCODE_BY_NAME,
    OFFSET_MAX,
    OFFSET_MIN,
    READ_WRITE_SIZE,
    REGISTER_MAX,
    REGISTER_MIN,
)
from src.errors import EncodeError
from src.ir import Instruction


def encode_instruction(instruction: Instruction) -> bytes:
    """Кодирует одну команду IR в little-endian байты."""
    opcode = OPCODE_BY_NAME.get(instruction.command)
    if opcode is None or instruction.a != opcode:
        raise EncodeError("Название команды и поле A не совпадают")
    if instruction.command == "load_const":
        return _encode_load_const(instruction)
    if instruction.command in {"read", "write"}:
        return _encode_memory(instruction)
    return _encode_max(instruction)


def encode_program(instructions: list[Instruction]) -> bytes:
    """Кодирует все команды и объединяет их байтовые записи."""
    return b"".join(encode_instruction(item) for item in instructions)


def _encode_load_const(instruction: Instruction) -> bytes:
    """Упаковывает поля команды LOAD_CONST."""
    _check_register(instruction.b)
    _check_range(instruction.c, LOAD_CONST_MIN, LOAD_CONST_MAX, "C")
    if instruction.d is not None:
        raise EncodeError("LOAD_CONST не использует поле D")
    raw = instruction.a | (instruction.b << B_SHIFT)
    raw |= (instruction.c & LOAD_CONST_MASK) << C_SHIFT
    return raw.to_bytes(LOAD_CONST_SIZE, BYTE_ORDER)


def _encode_memory(instruction: Instruction) -> bytes:
    """Упаковывает поля команд READ и WRITE."""
    _check_register(instruction.b)
    _check_register(instruction.d)
    _check_range(instruction.c, OFFSET_MIN, OFFSET_MAX, "C")
    raw = instruction.a | (instruction.b << B_SHIFT)
    raw |= instruction.c << C_SHIFT
    raw |= instruction.d << D_SHIFT
    return raw.to_bytes(READ_WRITE_SIZE, BYTE_ORDER)


def _encode_max(instruction: Instruction) -> bytes:
    """Упаковывает поля команды MAX."""
    _check_register(instruction.b)
    _check_register(instruction.c)
    if instruction.d is not None:
        raise EncodeError("MAX не использует поле D")
    raw = instruction.a | (instruction.b << B_SHIFT)
    raw |= instruction.c << C_SHIFT
    return raw.to_bytes(MAX_SIZE, BYTE_ORDER)


def _check_register(value: int | None) -> None:
    """Проверяет, что номер регистра помещается в шесть бит."""
    if value is None:
        raise EncodeError("Не задан номер регистра")
    _check_range(value, REGISTER_MIN, REGISTER_MAX, "номер регистра")


def _check_range(
    value: int, minimum: int, maximum: int, field: str
) -> None:
    """Проверяет целочисленный диапазон поля команды."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise EncodeError(f"Поле {field} должно быть целым числом")
    if value < minimum or value > maximum:
        raise EncodeError(
            f"Поле {field} должно быть от {minimum} до {maximum}"
        )
