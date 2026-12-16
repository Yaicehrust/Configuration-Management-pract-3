"""Проверки основного режима работы ассемблера."""

from src.assembler import main

SUCCESS_EXIT_CODE = 0
EXAMPLE_FILE = "examples/all_commands.yaml"
EXPECTED_BYTES = bytes.fromhex(
    "5B 6E 02 00 70 6A 80 04 65 C8 03 07 CF 11"
)


def test_cli_test_mode_and_binary_output(tmp_path, capsys) -> None:
    """Проверяет диагностический вывод и создание бинарного файла."""
    test_result = main([EXAMPLE_FILE, "--test"])
    output = capsys.readouterr().out
    assert test_result == SUCCESS_EXIT_CODE
    assert "LOAD_CONST" in output
    assert "Машинный код" in output
    assert "5B 6E 02 00" in output

    binary_path = tmp_path / "program.bin"
    result = main([EXAMPLE_FILE, "--output", str(binary_path)])
    assert result == SUCCESS_EXIT_CODE
    assert binary_path.read_bytes() == EXPECTED_BYTES
