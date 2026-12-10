#!/usr/bin/env bash
set -euo pipefail

python .claude/hooks/verify_tests.py "$@"
