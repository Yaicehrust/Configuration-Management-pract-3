"""Модели команд УВМ в формате IR."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Instruction:
    """Название команды и значения её полей."""

    command: str
    a: int
    b: int
    c: int
    d: int | None = None

    def to_dict(self) -> dict[str, str | int | None]:
        """Возвращает словарь с полями A, B, C и D."""
        return {
            "command": self.command,
            "A": self.a,
            "B": self.b,
            "C": self.c,
            "D": self.d,
        }
