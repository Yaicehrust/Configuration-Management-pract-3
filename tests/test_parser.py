"""Проверки преобразования YAML в промежуточное представление."""

import pytest

from src.errors import AssemblerError
from src.parser import parse_program

EXPECTED_FIELDS = [
    (3, 11, 311, None),
    (0, 14, 53, 36),
    (5, 12, 484, 56),
    (7, 57, 8, None),
]

def test_all_reference_commands() -> None:
    """Проверяет поля четырёх команд из спецификации."""
    document = {
        "program": [
            {"command": "load_const", "register": 11, "value": 311},
            {
                "command": "read", "base_register": 14,
                "offset": 53, "destination_register": 36,
            },
            {
                "command": "write", "source_register": 12,
                "base_register": 56, "offset": 484,
            },
            {
                "command": "max", "target_register": 57,
                "address_register": 8,
            },
        ]
    }
    instructions = parse_program(document)
    fields = [(item.a, item.b, item.c, item.d) for item in instructions]
    assert fields == EXPECTED_FIELDS


def test_load_const_accepts_signed_boundaries() -> None:
    """Проверяет минимальную и максимальную 22-битные константы."""
    values = [-(2**21), (2**21) - 1]
    document = {
        "program": [
            {"command": "load_const", "register": 0, "value": values[0]},
            {"command": "load_const", "register": 63, "value": values[1]},
        ]
    }
    instructions = parse_program(document)
    assert [item.c for item in instructions] == values


def test_rejects_invalid_register() -> None:
    """Отклоняет номер регистра за пределами диапазона."""
    document = {
        "program": [
            {"command": "max", "target_register": 64, "address_register": 0}
        ]
    }
    with pytest.raises(AssemblerError, match="target_register"):
        parse_program(document)


def test_rejects_unknown_command() -> None:
    """Сообщает об неизвестной команде YAML-программы."""
    with pytest.raises(AssemblerError, match="неизвестная команда"):
        parse_program({"program": [{"command": "jump"}]})
