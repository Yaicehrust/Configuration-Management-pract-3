"""Декодирование little-endian команд в промежуточное представление."""

from src.constants import (
    B_SHIFT,
    BYTE_ORDER,
    C_SHIFT,
    D_SHIFT,
    LOAD_CONST_BITS,
    LOAD_CONST_MASK,
    LOAD_CONST_OPCODE,
    LOAD_CONST_RESERVED_SHIFT,
    MAX_OPCODE,
    MAX_RESERVED_SHIFT,
    NAME_BY_OPCODE,
    OPCODE_MASK,
    READ_OPCODE,
    READ_WRITE_RESERVED_SHIFT,
    REGISTER_MASK,
    SIZE_BY_OPCODE,
    WRITE_OPCODE,
    OFFSET_MASK,
)
from src.errors import EncodeError
from src.ir import Instruction


def instruction_size(first_byte: int) -> int:
    """Возвращает размер команды по трём младшим битам первого байта."""
    opcode = first_byte & OPCODE_MASK
    try:
        return SIZE_BY_OPCODE[opcode]
    except KeyError as error:
        raise EncodeError(f"Неизвестный код операции: {opcode}") from error


def decode_instruction(data: bytes) -> Instruction:
    """Декодирует одну полную машинную команду."""
    if not data:
        raise EncodeError("Не хватает байтов для чтения команды")
    opcode = data[0] & OPCODE_MASK
    size = instruction_size(data[0])
    if len(data) != size:
        raise EncodeError(f"Команда должна занимать {size} байт")
    raw = int.from_bytes(data, BYTE_ORDER)
    if opcode == LOAD_CONST_OPCODE:
        return _decode_load(raw)
    if opcode in {READ_OPCODE, WRITE_OPCODE}:
        return _decode_memory(raw, opcode)
    if opcode == MAX_OPCODE:
        return _decode_max(raw)
    raise EncodeError(f"Неизвестный код операции: {opcode}")


def decode_program(data: bytes) -> list[Instruction]:
    """Декодирует последовательность команд до конца бинарного файла."""
    instructions = []
    position = 0
    while position < len(data):
        size = instruction_size(data[position])
        end = position + size
        if end > len(data):
            raise EncodeError("Бинарная программа содержит обрезанную команду")
        instructions.append(decode_instruction(data[position:end]))
        position = end
    return instructions


def _decode_load(raw: int) -> Instruction:
    """Декодирует LOAD_CONST и восстанавливает знаковую константу."""
    if raw >> LOAD_CONST_RESERVED_SHIFT:
        raise EncodeError("Ненулевой зарезервированный бит LOAD_CONST")
    register = (raw >> B_SHIFT) & REGISTER_MASK
    value = (raw >> C_SHIFT) & LOAD_CONST_MASK
    sign_bit = 1 << (LOAD_CONST_BITS - 1)
    if value & sign_bit:
        value -= 1 << LOAD_CONST_BITS
    return Instruction("load_const", LOAD_CONST_OPCODE, register, value)


def _decode_memory(raw: int, opcode: int) -> Instruction:
    """Декодирует поля команд READ и WRITE."""
    if raw >> READ_WRITE_RESERVED_SHIFT:
        raise EncodeError("Ненулевые зарезервированные биты READ/WRITE")
    register_b = (raw >> B_SHIFT) & REGISTER_MASK
    offset = (raw >> C_SHIFT) & OFFSET_MASK
    register_d = (raw >> D_SHIFT) & REGISTER_MASK
    name = NAME_BY_OPCODE[opcode]
    return Instruction(name, opcode, register_b, offset, register_d)


def _decode_max(raw: int) -> Instruction:
    """Декодирует короткую команду MAX."""
    if raw >> MAX_RESERVED_SHIFT:
        raise EncodeError("Ненулевые зарезервированные биты MAX")
    target = (raw >> B_SHIFT) & REGISTER_MASK
    address = (raw >> C_SHIFT) & REGISTER_MASK
    return Instruction("max", MAX_OPCODE, target, address)
