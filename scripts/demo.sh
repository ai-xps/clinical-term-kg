#!/usr/bin/env bash
# End-to-end smoke: import → project → tests → health → normalise samples.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if [[ ! -d .venv ]]; then
  python -m venv .venv
fi
# shellcheck disable=SC1091
source .venv/bin/activate
pip install -e ".[dev]" -q

echo "== pytest =="
pytest -q

echo "== project =="
ctkg-project

echo "== health =="
python - <<'PY'
from ctkg.service import health_report
import json
report = health_report()
print(json.dumps(report, indent=2))
assert report["status"] == "ok", report
assert report["shacl_conforms"] is True
assert report["projection_present"] is True
PY

echo "== normalise samples =="
python - <<'PY'
from ctkg.service import get_normaliser, load_current_release
norm = get_normaliser(load_current_release())
for surface in ["STEMI", "No chest pain", "PATH-ACS-STEMI", "severe left-sided chest pain"]:
    result = norm.normalise(surface)
    print(surface, "->", result.outcome, result.coding.code if result.coding else result.abstain_reason)
PY

echo "== demo ok (not clinically validated) =="
