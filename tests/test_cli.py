"""Проверки CLI ассемблера."""

import json

from src.assembler import main


EXAMPLE_FILE = "examples/all_commands.yaml"


def test_test_mode_prints_ir(capsys) -> None:
    """Проверяет вывод IR в тестовом режиме."""
    result = main([EXAMPLE_FILE, "--test"])
    output = capsys.readouterr().out

    assert result == 0
    assert "LOAD_CONST" in output
    assert "A = 3" in output
    assert "B = 11" in output
    assert "C = 311" in output
    assert "READ" in output
    assert "WRITE" in output
    assert "MAX" in output


def test_normal_mode_writes_json(tmp_path) -> None:
    """Проверяет сохранение IR в JSON-файл."""
    output_file = tmp_path / "program.ir.json"

    result = main([EXAMPLE_FILE, "--output", str(output_file)])
    data = json.loads(output_file.read_text(encoding="utf-8"))

    assert result == 0
    assert len(data) == 4
    assert data[0] == {
        "command": "load_const",
        "A": 3,
        "B": 11,
        "C": 311,
        "D": None,
    }
