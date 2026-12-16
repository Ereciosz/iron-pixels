#!/usr/bin/env bash
# Syntax-checks the game script, the service worker and the Worker without running anything.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 - <<'PY'
import re, pathlib
s = pathlib.Path('index.html').read_text()
scripts = re.findall(r'<script>([\s\S]*?)</script>', s)
pathlib.Path('tests/out').mkdir(exist_ok=True)
for i, js in enumerate(scripts): pathlib.Path(f'tests/out/script{i}.js').write_text(js)
PY
for f in tests/out/script*.js sw.js; do node --check "$f"; done
node --input-type=module --check < worker/src/index.js
echo "syntax ok"
