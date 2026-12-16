"""Преобразование YAML-программы в IR."""

from pathlib import Path
from typing import Any, Callable

import yaml

from src.errors import AssemblerError
from src.ir import Instruction

REGISTER_MIN = 0
REGISTER_MAX = 63
LOAD_VALUE_MIN = -(2**21)
LOAD_VALUE_MAX = (2**21) - 1
OFFSET_MIN = 0
OFFSET_MAX = (2**12) - 1

ParserFunction = Callable[[dict[str, Any], int], Instruction]


def _as_mapping(value: Any, context: str) -> dict[str, Any]:
    """Проверяет словарь."""
    if not isinstance(value, dict):
        raise AssemblerError(f"{context}: ожидался YAML-объект")
    return value


def _check_keys(
    data: dict[str, Any], expected: set[str], context: str
) -> None:
    """Проверяет набор полей словаря."""
    actual = set(data)
    missing = expected - actual
    unknown = actual - expected
    if missing:
        names = ", ".join(sorted(missing))
        message = (
            f"{context}: нет обязательных полей: {names}"
        )
        raise AssemblerError(message)
    if unknown:
        names = ", ".join(sorted(unknown))
        message = f"{context}: неизвестные поля: {names}"
        raise AssemblerError(message)


def _get_integer(
    data: dict[str, Any],
    key: str,
    minimum: int,
    maximum: int,
    context: str,
) -> int:
    """Проверяет тип и диапазон целого поля."""
    value = data[key]
    if isinstance(value, bool) or not isinstance(value, int):
        raise AssemblerError(
            f"{context}: поле '{key}' должно быть "
            "целым числом"
        )
    if not minimum <= value <= maximum:
        message = (
            f"{context}: поле '{key}' должно быть "
            f"от {minimum} до {maximum}"
        )
        raise AssemblerError(message)
    return value


def _parse_load(data: dict[str, Any], number: int) -> Instruction:
    """Разбирает команду загрузки константы."""
    context = f"Команда {number} (load_const)"
    _check_keys(data, {"command", "register", "value"}, context)
    register = _get_integer(
        data, "register", REGISTER_MIN, REGISTER_MAX, context
    )
    value = _get_integer(
        data, "value", LOAD_VALUE_MIN, LOAD_VALUE_MAX, context
    )
    return Instruction("load_const", 3, register, value)


def _parse_read(data: dict[str, Any], number: int) -> Instruction:
    """Разбирает команду чтения из памяти."""
    context = f"Команда {number} (read)"
    expected = {
        "command", "base_register", "offset", "destination_register"
    }
    _check_keys(data, expected, context)
    base = _get_integer(
        data, "base_register", REGISTER_MIN, REGISTER_MAX, context
    )
    offset = _get_integer(data, "offset", OFFSET_MIN, OFFSET_MAX, context)
    destination = _get_integer(
        data, "destination_register", REGISTER_MIN, REGISTER_MAX, context
    )
    return Instruction("read", 0, base, offset, destination)


def _parse_write(data: dict[str, Any], number: int) -> Instruction:
    """Разбирает команду записи в память."""
    context = f"Команда {number} (write)"
    expected = {
        "command", "source_register", "base_register", "offset"
    }
    _check_keys(data, expected, context)
    source = _get_integer(
        data, "source_register", REGISTER_MIN, REGISTER_MAX, context
    )
    base = _get_integer(
        data, "base_register", REGISTER_MIN, REGISTER_MAX, context
    )
    offset = _get_integer(data, "offset", OFFSET_MIN, OFFSET_MAX, context)
    return Instruction("write", 5, source, offset, base)


def _parse_max(data: dict[str, Any], number: int) -> Instruction:
    """Разбирает команду поиска максимума."""
    context = f"Команда {number} (max)"
    expected = {"command", "target_register", "address_register"}
    _check_keys(data, expected, context)
    target = _get_integer(
        data, "target_register", REGISTER_MIN, REGISTER_MAX, context
    )
    address = _get_integer(
        data, "address_register", REGISTER_MIN, REGISTER_MAX, context
    )
    return Instruction("max", 7, target, address)


PARSERS: dict[str, ParserFunction] = {
    "load_const": _parse_load,
    "read": _parse_read,
    "write": _parse_write,
    "max": _parse_max,
}


def parse_instruction(raw: Any, number: int) -> Instruction:
    """Выбирает разборщик команды."""
    context = f"Команда {number}"
    data = _as_mapping(raw, context)
    command = data.get("command")
    if not isinstance(command, str):
        raise AssemblerError(
            f"{context}: поле 'command' должно быть "
            "строкой"
        )
    parser = PARSERS.get(command)
    if parser is None:
        available = ", ".join(PARSERS)
        message = (
            f"{context}: неизвестная команда '{command}'. "
            f"Доступны: {available}"
        )
        raise AssemblerError(message)
    return parser(data, number)


def parse_program(document: Any) -> list[Instruction]:
    """Создаёт список команд IR."""
    root = _as_mapping(document, "Документ")
    _check_keys(root, {"program"}, "Документ")
    program = root["program"]
    if not isinstance(program, list) or not program:
        raise AssemblerError(
            "Поле 'program' должно быть непустым "
            "списком"
        )
    return [
        parse_instruction(raw, index)
        for index, raw in enumerate(program, start=1)
    ]


def parse_yaml_file(path: Path) -> list[Instruction]:
    """Читает файл и создаёт список IR-команд."""
    content = path.read_text(encoding="utf-8")
    document = yaml.safe_load(content)
    return parse_program(document)
