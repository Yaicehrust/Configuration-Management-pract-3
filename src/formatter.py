"""Форматирование IR."""

from src.ir import Instruction


def format_ir(instructions: list[Instruction]) -> str:
    """Формирует отчёт по IR."""
    lines = [f"IR: {len(instructions)} команд"]
    for index, instruction in enumerate(instructions, start=1):
        value_d = "—" if instruction.d is None else str(instruction.d)
        lines.append(f"\n[{index}] {instruction.command.upper()}")
        lines.append(f"  A = {instruction.a}")
        lines.append(f"  B = {instruction.b}")
        lines.append(f"  C = {instruction.c}")
        lines.append(f"  D = {value_d}")
    return "\n".join(lines)
