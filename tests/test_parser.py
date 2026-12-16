"""Проверки преобразования YAML в IR."""

import pytest

from src.errors import AssemblerError
from src.parser import parse_program

LOAD_OPCODE = 3
READ_OPCODE = 0
WRITE_OPCODE = 5
MAX_OPCODE = 7


def test_all_reference_commands() -> None:
    """Проверяет поля команд."""
    document = {
        "program": [
            {"command": "load_const", "register": 11, "value": 311},
            {
                "command": "read",
                "base_register": 14,
                "offset": 53,
                "destination_register": 36,
            },
            {
                "command": "write",
                "source_register": 12,
                "base_register": 56,
                "offset": 484,
            },
            {
                "command": "max",
                "target_register": 57,
                "address_register": 8,
            },
        ]
    }

    instructions = parse_program(document)
    fields = [(item.a, item.b, item.c, item.d) for item in instructions]

    assert fields == [
        (LOAD_OPCODE, 11, 311, None),
        (READ_OPCODE, 14, 53, 36),
        (WRITE_OPCODE, 12, 484, 56),
        (MAX_OPCODE, 57, 8, None),
    ]


def test_load_const_accepts_signed_boundaries() -> None:
    """Проверяет границы знаковой константы."""
    values = [-(2**21), (2**21) - 1]
    document = {
        "program": [
            {"command": "load_const", "register": 0, "value": values[0]},
            {"command": "load_const", "register": 63, "value": values[1]},
        ]
    }

    instructions = parse_program(document)

    assert [item.c for item in instructions] == values


def test_rejects_load_const_outside_signed_range() -> None:
    """Отклоняет слишком большую константу."""
    document = {
        "program": [
            {"command": "load_const", "register": 1, "value": 2**21}
        ]
    }

    with pytest.raises(AssemblerError, match="value"):
        parse_program(document)


def test_rejects_register_outside_range() -> None:
    """Отклоняет неверный номер регистра."""
    document = {
        "program": [
            {"command": "max", "target_register": 64, "address_register": 0}
        ]
    }

    with pytest.raises(AssemblerError, match="target_register"):
        parse_program(document)


def test_rejects_negative_offset() -> None:
    """Отклоняет отрицательное смещение."""
    document = {
        "program": [
            {
                "command": "read",
                "base_register": 0,
                "offset": -1,
                "destination_register": 1,
            }
        ]
    }

    with pytest.raises(AssemblerError, match="offset"):
        parse_program(document)


def test_rejects_unknown_command() -> None:
    """Сообщает об неизвестной команде."""
    error_text = "неизвестная команда"
    with pytest.raises(AssemblerError, match=error_text):
        parse_program({"program": [{"command": "jump"}]})


def test_rejects_missing_field() -> None:
    """Проверяет обязательные поля."""
    document = {"program": [{"command": "load_const", "register": 1}]}

    error_text = "обязательных полей"
    with pytest.raises(AssemblerError, match=error_text):
        parse_program(document)


def test_rejects_unknown_field() -> None:
    """Отклоняет лишнее поле YAML-команды."""
    document = {
        "program": [
            {
                "command": "max",
                "target_register": 1,
                "address_register": 2,
                "extra": 3,
            }
        ]
    }

    with pytest.raises(AssemblerError, match="неизвестные поля"):
        parse_program(document)


def test_rejects_boolean_as_integer() -> None:
    """Отклоняет логическое значение."""
    document = {
        "program": [
            {"command": "load_const", "register": True, "value": 10}
        ]
    }

    error_text = "должно быть целым"
    with pytest.raises(AssemblerError, match=error_text):
        parse_program(document)


def test_rejects_empty_program() -> None:
    """Отклоняет пустую программу."""
    with pytest.raises(AssemblerError, match="непустым списком"):
        parse_program({"program": []})
