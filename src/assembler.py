"""CLI ассемблера, преобразующего YAML в бинарную программу УВМ."""

import argparse
import sys
from pathlib import Path

from src.codec import encode_program
from src.errors import AssemblerError
from src.formatter import format_ir, format_machine_code
from src.parser import parse_yaml_file

DEFAULT_OUTPUT = Path("output/program.bin")


def build_argument_parser() -> argparse.ArgumentParser:
    """Создаёт описание параметров командной строки ассемблера."""
    parser = argparse.ArgumentParser(description="Ассемблер учебной УВМ")
    parser.add_argument("input", type=Path, help="Входной YAML-файл")
    parser.add_argument(
        "-o", "--output", type=Path, default=DEFAULT_OUTPUT,
        help="Путь для сохранения бинарного файла"
    )
    parser.add_argument(
        "--test", action="store_true",
        help="Показать IR и машинные байты без сохранения файла"
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Разбирает YAML, кодирует команды и сохраняет бинарный файл."""
    args = build_argument_parser().parse_args(argv)
    try:
        instructions = parse_yaml_file(args.input)
        binary = encode_program(instructions)
        if args.test:
            print(format_ir(instructions))
            print()
            print(format_machine_code(instructions))
            return 0
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes(binary)
    except (AssemblerError, OSError) as error:
        print(f"Ошибка ассемблера: {error}", file=sys.stderr)
        return 1
    print(f"Создан файл: {args.output} ({len(binary)} байт)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
