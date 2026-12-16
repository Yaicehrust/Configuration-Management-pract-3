"""Преобразование YAML-программы в промежуточное представление IR."""

from pathlib import Path
from typing import Any, Callable

import yaml

from src.errors import AssemblerError
from src.ir import Instruction

from src.constants import (
    LOAD_CONST_MAX,
    LOAD_CONST_MIN,
    LOAD_CONST_OPCODE,
    MAX_OPCODE,
    OFFSET_MAX,
    OFFSET_MIN,
    READ_OPCODE,
    REGISTER_MAX,
    REGISTER_MIN,
    WRITE_OPCODE,
)
from src.errors import AssemblerError

ParserFunction = Callable[[dict[str, Any], int], Instruction]


def _as_mapping(value: Any, context: str) -> dict[str, Any]:
    """Проверяет, что YAML-значение является словарём."""
    if not isinstance(value, dict):
        raise AssemblerError(f"{context}: ожидался YAML-объект")
    return value


def _check_keys(
    data: dict[str, Any], expected: set[str], context: str
) -> None:
    """Проверяет отсутствие пропущенных и неизвестных полей."""
    actual = set(data)
    missing = expected - actual
    unknown = actual - expected
    if missing:
        names = ", ".join(sorted(missing))
        raise AssemblerError(f"{context}: нет обязательных полей: {names}")
    if unknown:
        names = ", ".join(sorted(map(str, unknown)))
        raise AssemblerError(f"{context}: неизвестные поля: {names}")


def _get_integer(
    data: dict[str, Any],
    key: str,
    minimum: int,
    maximum: int,
    context: str,
) -> int:
    """Проверяет тип и диапазон целого поля YAML."""
    value = data[key]
    if isinstance(value, bool) or not isinstance(value, int):
        message = f"{context}: поле '{key}' должно быть целым числом"
        raise AssemblerError(message)
    if value < minimum or value > maximum:
        raise AssemblerError(
            f"{context}: поле '{key}' должно быть от {minimum} до {maximum}"
        )
    return value


def _parse_load(data: dict[str, Any], number: int) -> Instruction:
    """Преобразует YAML-команду загрузки константы в IR."""
    context = f"Команда {number} (load_const)"
    _check_keys(data, {"command", "register", "value"}, context)
    register = _get_integer(
        data, "register", REGISTER_MIN, REGISTER_MAX, context
    )
    value = _get_integer(
        data, "value", LOAD_CONST_MIN, LOAD_CONST_MAX, context
    )
    return Instruction("load_const", LOAD_CONST_OPCODE, register, value)


def _parse_read(data: dict[str, Any], number: int) -> Instruction:
    """Преобразует YAML-команду чтения из памяти в IR."""
    context = f"Команда {number} (read)"
    fields = {"command", "base_register", "offset", "destination_register"}
    _check_keys(data, fields, context)
    base = _get_integer(
        data, "base_register", REGISTER_MIN, REGISTER_MAX, context
    )
    offset = _get_integer(data, "offset", OFFSET_MIN, OFFSET_MAX, context)
    dest = _get_integer(
        data, "destination_register", REGISTER_MIN, REGISTER_MAX, context
    )
    return Instruction("read", READ_OPCODE, base, offset, dest)


def _parse_write(data: dict[str, Any], number: int) -> Instruction:
    """Преобразует YAML-команду записи в память в IR."""
    context = f"Команда {number} (write)"
    fields = {"command", "source_register", "base_register", "offset"}
    _check_keys(data, fields, context)
    source = _get_integer(
        data, "source_register", REGISTER_MIN, REGISTER_MAX, context
    )
    base = _get_integer(
        data, "base_register", REGISTER_MIN, REGISTER_MAX, context
    )
    offset = _get_integer(data, "offset", OFFSET_MIN, OFFSET_MAX, context)
    return Instruction("write", WRITE_OPCODE, source, offset, base)


def _parse_max(data: dict[str, Any], number: int) -> Instruction:
    """Преобразует YAML-команду MAX в IR."""
    context = f"Команда {number} (max)"
    fields = {"command", "target_register", "address_register"}
    _check_keys(data, fields, context)
    target = _get_integer(
        data, "target_register", REGISTER_MIN, REGISTER_MAX, context
    )
    address = _get_integer(
        data, "address_register", REGISTER_MIN, REGISTER_MAX, context
    )
    return Instruction("max", MAX_OPCODE, target, address)


PARSERS: dict[str, ParserFunction] = {
    "load_const": _parse_load,
    "read": _parse_read,
    "write": _parse_write,
    "max": _parse_max,
}


def parse_instruction(raw: Any, number: int) -> Instruction:
    """Находит разборщик команды и проверяет её параметры."""
    context = f"Команда {number}"
    data = _as_mapping(raw, context)
    command = data.get("command")
    if not isinstance(command, str):
        raise AssemblerError(f"{context}: поле 'command' должно быть строкой")
    parser = PARSERS.get(command)
    if parser is None:
        raise AssemblerError(f"{context}: неизвестная команда '{command}'")
    return parser(data, number)


def parse_program(document: Any) -> list[Instruction]:
    """Проверяет структуру YAML и создаёт список IR-команд."""
    root = _as_mapping(document, "Документ")
    _check_keys(root, {"program"}, "Документ")
    program = root["program"]
    if not isinstance(program, list) or not program:
        raise AssemblerError("Поле 'program' должно быть непустым списком")
    return [
        parse_instruction(raw, index)
        for index, raw in enumerate(program, start=1)
    ]


def parse_yaml_file(path: str | Path) -> list[Instruction]:
    """Читает YAML-файл и преобразует его содержимое в IR."""
    try:
        content = Path(path).read_text(encoding="utf-8")
        document = yaml.safe_load(content)
    except (OSError, UnicodeError, yaml.YAMLError) as error:
        raise AssemblerError(f"Не удалось прочитать YAML: {error}") from error
    return parse_program(document)
