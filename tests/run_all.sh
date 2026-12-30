#!/usr/bin/env bash
# Runs every check: syntax, single-player smoke test, phone test, desert/swamp test, light and weather test. COOP=1 adds the two-browser co-op test
# (co-op is switched off in the menu and its code is frozen, so it is not part of the normal run).
set -euo pipefail
cd "$(dirname "$0")/.."
tests/check_syntax.sh
python3 tests/smoke.py
python3 tests/phone.py
python3 tests/maps.py
python3 tests/lights.py
if [ "${COOP:-}" = 1 ]; then node tests/mock_signal.js & MOCK=$!; trap 'kill $MOCK' EXIT; sleep 1; python3 tests/coop.py; fi
