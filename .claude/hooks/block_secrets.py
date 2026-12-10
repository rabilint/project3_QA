"""PreToolUse / Pre-commit security guardrail: blocks hardcoded secrets and dangerous commands."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SECRET_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("OpenAI / API key (sk-...)", re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b")),
    ("GitHub token (ghp_/gho_)", re.compile(r"\bgh[po]_[A-Za-z0-9]{20,}\b")),
    ("AWS Access Key ID", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Private key header", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    (
        "Hardcoded Bearer token",
        re.compile(r"""['"]Bearer\s+[A-Za-z0-9._\-]{12,}['"]"""),
    ),
    (
        "Hardcoded credential assignment",
        re.compile(
            r"""\b(?:API_KEY|SECRET_KEY|ACCESS_TOKEN|AUTH_TOKEN|DB_PASSWORD|PASSWORD|PASSWD)\s*=\s*['"][^'"]{4,}['"]""",
            re.IGNORECASE,
        ),
    ),
]

DANGEROUS_COMMAND_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("Recursive force delete on root/home", re.compile(r"\brm\s+-[a-zA-Z]*r[a-zA-Z]*f[a-zA-Z]*\s+(/|~|\$HOME|\*)")),
    ("Windows force recursive delete", re.compile(r"\b(?:del|rmdir|rd)\b.*(?:/s|/q)", re.IGNORECASE)),
    ("Force push to remote", re.compile(r"\bgit\s+push\b.*(?:--force|-f)\b")),
    ("Piped remote script execution", re.compile(r"\b(?:curl|wget)\b.*\|\s*(?:sh|bash|pwsh)\b")),
    ("Destructive SQL drop", re.compile(r"\bDROP\s+(?:DATABASE|TABLE)\b", re.IGNORECASE)),
]

SKIP_PATH_PARTS = {".git", "__pycache__", ".pytest_cache", "reports", ".claude/hooks"}


def _should_skip(path: Path) -> bool:
    norm = path.as_posix()
    return any(part in norm for part in SKIP_PATH_PARTS)


def scan_text(text: str, source_label: str) -> list[str]:
    """Scan text content line by line for potential secrets."""
    violations: list[str] = []
    for line_no, line in enumerate(text.splitlines(), start=1):
        if "# noqa: secret" in line or "os.getenv" in line or "os.environ" in line:
            continue
        for name, pattern in SECRET_PATTERNS:
            if pattern.search(line):
                violations.append(
                    f"[SECURITY BLOCK] {source_label}:{line_no} -> {name}"
                )
    return violations


def scan_command(command: str) -> list[str]:
    """Scan shell command string for destructive patterns."""
    violations: list[str] = []
    for name, pattern in DANGEROUS_COMMAND_PATTERNS:
        if pattern.search(command):
            violations.append(f"[SECURITY BLOCK] Dangerous command detected: {name}")
    return violations


def _collect_files(paths: list[str]) -> list[Path]:
    collected: list[Path] = []
    for raw in paths:
        p = Path(raw)
        if p.is_dir():
            for child in p.rglob("*"):
                if child.is_file() and not _should_skip(child):
                    collected.append(child)
        elif p.is_file() and not _should_skip(p):
            collected.append(p)
    return collected


def handle_stdin_hook() -> int:
    """Process Claude Code PreToolUse JSON payload from stdin."""
    raw = sys.stdin.read().strip()
    if not raw:
        return 0

    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        return 0

    tool_name = payload.get("tool_name", "")
    tool_input = payload.get("tool_input", {}) or {}
    violations: list[str] = []

    if tool_name in {"Write", "Edit", "MultiEdit"}:
        file_path = tool_input.get("file_path", "unknown")
        if not _should_skip(Path(file_path)):
            content = (
                tool_input.get("content")
                or tool_input.get("new_string")
                or ""
            )
            if not content and "edits" in tool_input:
                content = "\n".join(
                    e.get("new_string", "") for e in tool_input.get("edits", [])
                )
            violations.extend(scan_text(content, file_path))
    elif tool_name == "Bash":
        cmd = tool_input.get("command", "")
        violations.extend(scan_command(cmd))

    if violations:
        print("\n".join(violations), file=sys.stderr)
        print(
            "Hint: Use os.getenv(...) for credentials or remove destructive flags.",
            file=sys.stderr,
        )
        return 2
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Secret and dangerous command guardrail.")
    parser.add_argument("--files", nargs="*", help="Files or directories to scan.")
    parser.add_argument("--command", help="Shell command string to validate.")
    args = parser.parse_args()

    if args.files is None and args.command is None:
        return handle_stdin_hook()

    violations: list[str] = []
    if args.command:
        violations.extend(scan_command(args.command))

    if args.files:
        for file_path in _collect_files(args.files):
            try:
                text = file_path.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            violations.extend(scan_text(text, file_path.as_posix()))

    if violations:
        print("\n".join(violations), file=sys.stderr)
        return 2

    print("[block_secrets] OK: No secrets or dangerous commands detected.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
