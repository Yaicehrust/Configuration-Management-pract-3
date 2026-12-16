"""Форматирование промежуточного и машинного представлений."""

from src.codec import encode_instruction
from src.ir import Instruction


def format_ir(instructions: list[Instruction]) -> str:
    """Создаёт читаемый отчёт о полях IR-команд."""
    lines = [f"IR: {len(instructions)} команд"]
    for index, instruction in enumerate(instructions, start=1):
        value_d = "—" if instruction.d is None else str(instruction.d)
        lines.append(f"\n[{index}] {instruction.command.upper()}")
        lines.append(f"  A = {instruction.a}")
        lines.append(f"  B = {instruction.b}")
        lines.append(f"  C = {instruction.c}")
        lines.append(f"  D = {value_d}")
    return "\n".join(lines)


def format_machine_code(instructions: list[Instruction]) -> str:
    """Показывает байты каждой команды в шестнадцатеричном виде."""
    lines = [f"Машинный код: {len(instructions)} команд"]
    for index, instruction in enumerate(instructions, start=1):
        encoded = encode_instruction(instruction)
        hex_bytes = " ".join(f"{byte:02X}" for byte in encoded)
        lines.append(
            f"[{index}] {instruction.command.upper()}: {hex_bytes}"
        )
    return "\n".join(lines)
