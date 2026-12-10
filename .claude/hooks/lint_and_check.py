"""PostToolUse / Pre-commit quality hook: runs ruff/flake8 and AST QA anti-pattern checks."""

from __future__ import annotations

import argparse
import ast
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ABSOLUTE_XPATH_RE = re.compile(r"""['"]/html/body(?:/|\[|['"])""")


def _collect_py_files(paths: list[str]) -> list[Path]:
    files: list[Path] = []
    for raw in paths:
        p = Path(raw)
        if p.is_dir():
            for child in p.rglob("*.py"):
                if "__pycache__" not in child.parts:
                    files.append(child)
        elif p.is_file() and p.suffix == ".py":
            files.append(p)
    return files


def _has_assertion(func_node: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    for node in ast.walk(func_node):
        if isinstance(node, ast.Assert):
            return True
        if isinstance(node, ast.Call):
            func = node.func
            if isinstance(func, ast.Attribute) and func.attr == "raises":
                return True
            if isinstance(func, ast.Name) and func.id == "raises":
                return True
    return False


def _is_time_sleep_call(node: ast.Call) -> bool:
    if isinstance(node.func, ast.Attribute):
        if (
            isinstance(node.func.value, ast.Name)
            and node.func.value.id == "time"
            and node.func.attr == "sleep"
        ):
            return True
    if isinstance(node.func, ast.Name) and node.func.id == "sleep":
        return True
    return False


def _is_print_call(node: ast.Call) -> bool:
    return isinstance(node.func, ast.Name) and node.func.id == "print"


def _is_direct_driver_find(node: ast.Call) -> bool:
    if isinstance(node.func, ast.Attribute):
        return node.func.attr in {"find_element", "find_elements"}
    return False


def check_python_file(path: Path) -> list[str]:
    """Run AST and regex QA rules on a single Python file."""
    issues: list[str] = []
    norm = path.as_posix()
    try:
        source = path.read_text(encoding="utf-8-sig")
    except OSError as exc:
        return [f"[QA LINT] Cannot read {norm}: {exc}"]

    try:
        tree = ast.parse(source, filename=norm)
    except SyntaxError as exc:
        return [f"[SYNTAX ERROR] {norm}:{exc.lineno}: {exc.msg}"]

    is_ui_or_page = "tests/ui/" in norm or "/pages/" in norm or norm.startswith("pages/")
    is_test_file = "/tests/" in norm or norm.startswith("tests/")
    is_ui_test = "tests/ui/" in norm

    for line_no, line in enumerate(source.splitlines(), start=1):
        if ABSOLUTE_XPATH_RE.search(line):
            issues.append(
                f"[QA ANTIPATTERN] {norm}:{line_no} -> Brittle absolute XPath (/html/body/...) is forbidden."
            )

    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            if is_ui_or_page and _is_time_sleep_call(node):
                issues.append(
                    f"[QA ANTIPATTERN] {norm}:{node.lineno} -> time.sleep() is forbidden in UI tests and Page Objects; use WebDriverWait."
                )
            if (is_test_file or is_ui_or_page) and _is_print_call(node):
                issues.append(
                    f"[QA ANTIPATTERN] {norm}:{node.lineno} -> print() is forbidden; use get_logger(__name__)."
                )
            if is_ui_test and _is_direct_driver_find(node):
                issues.append(
                    f"[QA ANTIPATTERN] {norm}:{node.lineno} -> Direct find_element() in tests/ui/ violates Page Object Model."
                )

        if (
            isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
            and is_test_file
            and node.name.startswith("test_")
            and not _has_assertion(node)
        ):
            issues.append(
                f"[QA ANTIPATTERN] {norm}:{node.lineno} -> Test '{node.name}' has no assert or pytest.raises."
            )

    return issues


def run_external_linter(files: list[Path]) -> list[str]:
    """Run ruff or flake8 if installed in the environment."""
    if not files:
        return []
    str_files = [str(f) for f in files]
    ruff_bin = shutil.which("ruff")
    if ruff_bin:
        proc = subprocess.run(
            [ruff_bin, "check", *str_files],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0:
            return [f"[RUFF]\n{proc.stdout.strip() or proc.stderr.strip()}"]
        return []

    flake8_bin = shutil.which("flake8")
    if flake8_bin:
        proc = subprocess.run(
            [flake8_bin, "--max-line-length=100", *str_files],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0:
            return [f"[FLAKE8]\n{proc.stdout.strip() or proc.stderr.strip()}"]
    return []


def handle_stdin_hook() -> int:
    """Process Claude Code PostToolUse JSON payload from stdin."""
    raw = sys.stdin.read().strip()
    if not raw:
        return 0
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        return 0

    tool_input = payload.get("tool_input", {}) or {}
    file_path = tool_input.get("file_path")
    if not file_path:
        return 0

    files = _collect_py_files([file_path])
    if not files:
        return 0

    issues: list[str] = []
    for f in files:
        issues.extend(check_python_file(f))
    issues.extend(run_external_linter(files))

    if issues:
        print("\n".join(issues), file=sys.stderr)
        return 2
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="QA code quality and anti-pattern checker.")
    parser.add_argument("--files", nargs="*", help="Python files or directories to check.")
    args = parser.parse_args()

    if args.files is None:
        return handle_stdin_hook()

    files = _collect_py_files(args.files)
    issues: list[str] = []
    for f in files:
        issues.extend(check_python_file(f))
    issues.extend(run_external_linter(files))

    if issues:
        print("\n".join(issues), file=sys.stderr)
        return 2

    print(f"[lint_and_check] OK: {len(files)} Python file(s) passed QA & lint checks.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
