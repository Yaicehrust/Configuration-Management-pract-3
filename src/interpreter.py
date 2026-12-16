"""CLI для запуска бинарной программы и выгрузки памяти в CSV."""

import argparse
import sys
from pathlib import Path

from src.cpu import CPU
from src.csv_dump import dump_memory_csv
from src.errors import AssemblerError


def build_argument_parser() -> argparse.ArgumentParser:
    """Создаёт параметры командной строки интерпретатора."""
    parser = argparse.ArgumentParser(description="Интерпретатор учебной УВМ")
    parser.add_argument("binary", type=Path, help="Бинарный файл программы")
    parser.add_argument(
        "--dump", type=Path, default=Path("output/memory.csv"),
        help="Путь к CSV-дампу памяти"
    )
    parser.add_argument("--start", type=int, default=0, help="Начало дампа")
    parser.add_argument("--end", type=int, default=128, help="Конец дампа")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Загружает программу, выполняет её и сохраняет CSV-дамп памяти."""
    args = build_argument_parser().parse_args(argv)
    try:
        program = args.binary.read_bytes()
        cpu = CPU(program)
        steps = cpu.run()
        dump_memory_csv(cpu.memory, args.dump, args.start, args.end)
    except (OSError, AssemblerError) as error:
        print(f"Ошибка интерпретатора: {error}", file=sys.stderr)
        return 1
    print(f"Выполнено команд: {steps}")
    print(f"CSV-дамп сохранён: {args.dump}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
