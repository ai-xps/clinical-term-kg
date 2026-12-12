.PHONY: install test project demo health lint serve compose-up compare sync

install:
	python -m venv .venv
	. .venv/bin/activate && pip install -e ".[dev]"

test:
	. .venv/bin/activate && pytest -q

project:
	. .venv/bin/activate && ctkg-project

sync:
	bash scripts/sync_projection_to_hip.sh

demo:
	bash scripts/demo.sh

health:
	. .venv/bin/activate && python -c "from ctkg.service import health_report; import json; print(json.dumps(health_report(), indent=2))"

lint:
	. .venv/bin/activate && ruff check src tests

serve:
	. .venv/bin/activate && uvicorn ctkg.api:app --host 127.0.0.1 --port 8001 --reload

compose-up:
	docker compose up --build

compare:
	cd ../healthcare_intel_platform && . .venv/bin/activate && python scripts/freeze_terminology_eval.py && python scripts/run_terminology_compare.py
