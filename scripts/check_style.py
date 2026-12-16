"""Check the Python style constraints used in the project review."""

import ast
import re
from pathlib import Path

MAX_LINE_LENGTH = 80
MAX_FILE_LINES = 1000
MAX_FUNCTION_LINES = 40
MAX_ARGUMENTS = 7
MAX_COMPLEXITY = 10


def complexity(node: ast.FunctionDef | ast.AsyncFunctionDef) -> int:
    """Estimate cyclomatic complexity using branching AST nodes."""
    score = 1
    branches = (ast.If, ast.For, ast.AsyncFor, ast.While, ast.IfExp)
    for child in ast.walk(node):
        if isinstance(child, branches):
            score += 1
        elif isinstance(child, ast.BoolOp):
            score += len(child.values) - 1
        elif isinstance(child, ast.ExceptHandler):
            score += 1
    return score


def argument_count(node: ast.FunctionDef | ast.AsyncFunctionDef) -> int:
    """Count positional, keyword-only and variadic function arguments."""
    count = len(node.args.posonlyargs) + len(node.args.args)
    count += len(node.args.kwonlyargs)
    count += int(node.args.vararg is not None)
    count += int(node.args.kwarg is not None)
    return count


def check_file(path: Path) -> list[str]:
    """Return style violations found in one Python source file."""
    source = path.read_text(encoding="utf-8")
    lines = source.splitlines()
    issues = []
    if len(lines) >= MAX_FILE_LINES:
        issues.append(f"{path}: файл длиннее {MAX_FILE_LINES - 1} строк")
    for number, line in enumerate(lines, start=1):
        if len(line) > MAX_LINE_LENGTH:
            issues.append(f"{path}:{number}: строка длиннее 80 символов")
    tree = ast.parse(source)
    if not ast.get_docstring(tree):
        issues.append(f"{path}: отсутствует docstring модуля")
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            _check_function(path, node, issues)
        if isinstance(node, ast.Compare):
            _check_comparison(path, node, issues)
    return issues


def _check_function(
    path: Path, node: ast.FunctionDef, issues: list[str]
) -> None:
    """Check length, arguments, complexity and documentation of a function."""
    length = node.end_lineno - node.lineno + 1
    if length > MAX_FUNCTION_LINES:
        issues.append(
            f"{path}:{node.lineno}: функция {node.name} длиннее 40 строк"
        )
    if argument_count(node) > MAX_ARGUMENTS:
        issues.append(f"{path}:{node.lineno}: слишком много аргументов")
    if complexity(node) > MAX_COMPLEXITY:
        issues.append(
            f"{path}:{node.lineno}: высокая цикломатическая сложность"
        )
    if not ast.get_docstring(node):
        issues.append(f"{path}:{node.lineno}: нет docstring у {node.name}")
    if not re.fullmatch(r"[a-z_][a-z0-9_]*", node.name):
        issues.append(
            f"{path}:{node.lineno}: имя {node.name} не соответствует PEP8"
        )


def _check_comparison(path: Path, node: ast.Compare, issues: list[str]) -> None:
    """Reject raw numeric literals used directly in comparisons."""
    values = [node.left, *node.comparators]
    for value in values:
        is_number = isinstance(value, ast.Constant)
        if is_number and isinstance(value.value, (int, float)):
            if not isinstance(value.value, bool):
                issues.append(
                    f"{path}:{node.lineno}: используйте именованную константу"
                )
                return


def main() -> int:
    """Check all Python modules in the source directory."""
    files = sorted(Path("src").glob("*.py"))
    issues = [issue for path in files for issue in check_file(path)]
    if issues:
        print("\n".join(issues))
        return 1
    print(f"Проверено файлов: {len(files)}. Ограничения соблюдены.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
