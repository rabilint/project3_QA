"""Stop / Verification hook: runs affected pytest tests and behave dry-run syntax check."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def _git_changed_files() -> list[str]:
    if not shutil.which("git"):
        return []
    proc = subprocess.run(
        ["git", "status", "--porcelain"],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        return []
    changed: list[str] = []
    for line in proc.stdout.splitlines():
        if len(line) > 3:
            path = line[3:].strip().strip('"')
            if " -> " in path:
                path = path.split(" -> ", 1)[1]
            changed.append(path)
    return changed


def main() -> int:
    parser = argparse.ArgumentParser(description="Verification hook for pytest and behave.")
    parser.add_argument("--all", action="store_true", help="Run full pytest and behave suite.")
    args = parser.parse_args()

    changed = _git_changed_files()
    test_targets: list[str] = []

    if args.all or not changed:
        test_targets = ["tests"]
    else:
        core_changed = any(
            p.startswith(("app/", "pages/", "utils/", "tests/conftest.py"))
            for p in changed
        )
        if core_changed:
            test_targets = ["tests"]
        else:
            test_targets = [
                p for p in changed if p.startswith("tests/") and p.endswith(".py") and Path(p).exists()
            ]
            if not test_targets:
                test_targets = ["tests"]

    print(f"[verify_tests] Running pytest on: {' '.join(test_targets)}")
    pytest_proc = subprocess.run(
        [sys.executable, "-m", "pytest", *test_targets],
        check=False,
    )
    if pytest_proc.returncode != 0:
        print("[verify_tests] FAILED: pytest exited with errors.", file=sys.stderr)
        return 2

    features_dir = Path("features")
    if features_dir.exists() and list(features_dir.glob("*.feature")):
        print("[verify_tests] Checking behave .feature syntax (--dry-run)...")
        behave_proc = subprocess.run(
            [sys.executable, "-m", "behave", "--dry-run", "--no-summary"],
            check=False,
        )
        if behave_proc.returncode != 0:
            print("[verify_tests] FAILED: behave feature syntax/steps check failed.", file=sys.stderr)
            return 2

    print("[verify_tests] OK: All verification checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
