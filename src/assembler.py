"""CLI ассемблера первого этапа."""

import argparse
import json
import sys
from pathlib import Path

import yaml

from src.errors import AssemblerError
from src.formatter import format_ir
from src.parser import parse_yaml_file

DEFAULT_OUTPUT = Path("output/program.ir.json")


def build_argument_parser() -> argparse.ArgumentParser:
    """Создаёт описание аргументов CLI."""
    description = (
        "Преобразование YAML-программы УВМ "
        "в промежуточное представление IR"
    )
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument(
        "input", type=Path, help="путь к входному YAML-файлу"
    )
    parser.add_argument(
        "-o", "--output", type=Path, default=DEFAULT_OUTPUT,
        help="путь для сохранения IR в JSON"
    )
    parser.add_argument(
        "--test", action="store_true",
        help="показать IR без сохранения файла"
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Обрабатывает входной YAML-файл."""
    arguments = build_argument_parser().parse_args(argv)
    try:
        instructions = parse_yaml_file(arguments.input)
        if arguments.test:
            print(format_ir(instructions))
            return 0
        arguments.output.parent.mkdir(parents=True, exist_ok=True)
        data = [item.to_dict() for item in instructions]
        text = json.dumps(data, ensure_ascii=False, indent=2)
        arguments.output.write_text(text + "\n", encoding="utf-8")
    except (AssemblerError, OSError, yaml.YAMLError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    print(f"IR сохранено в файл: {arguments.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
