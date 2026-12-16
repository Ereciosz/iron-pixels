#!/usr/bin/env bash
# Runs every check: syntax, single-player smoke test, two-browser co-op test.
set -euo pipefail
cd "$(dirname "$0")/.."
tests/check_syntax.sh
python3 tests/smoke.py
node tests/mock_signal.js & MOCK=$!; trap 'kill $MOCK' EXIT; sleep 1
python3 tests/coop.py
