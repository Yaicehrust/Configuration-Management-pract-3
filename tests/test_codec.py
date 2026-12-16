"""Проверки кодирования и декодирования команд УВМ."""

from src.codec import encode_program
from src.decoder import decode_program
from src.ir import Instruction
from src.parser import parse_yaml_file


REFERENCE_BYTES = bytes.fromhex(
    "5B 6E 02 00 70 6A 80 04 65 C8 03 07 CF 11"
)


def test_reference_machine_bytes() -> None:
    """Сравнивает байты четырёх команд с контрольными значениями."""
    instructions = parse_yaml_file("examples/all_commands.yaml")
    assert encode_program(instructions) == REFERENCE_BYTES


def test_signed_constant_round_trip() -> None:
    """Проверяет кодирование и декодирование отрицательной константы."""
    instruction = Instruction("load_const", 3, 9, -12345)
    decoded = decode_program(encode_program([instruction]))
    assert decoded == [instruction]


def test_decode_reference_command_count() -> None:
    """Проверяет декодирование всех команд контрольной программы."""
    decoded = decode_program(REFERENCE_BYTES)
    assert [item.command for item in decoded] == [
        "load_const", "read", "write", "max"
    ]
