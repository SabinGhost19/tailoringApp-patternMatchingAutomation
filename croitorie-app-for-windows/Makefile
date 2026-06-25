VENV := backend/.venv
PY := $(VENV)/bin/python
PIP := $(VENV)/bin/pip

.PHONY: install seed reseed test dev-api dev-ui build serve clean

install:
	python3 -m venv $(VENV)
	$(PIP) install --upgrade pip
	$(PIP) install -r backend/requirements.txt pytest
	cd frontend && npm install

seed:
	$(PY) -m backend.seed

reseed:
	$(PY) -m backend.seed --reset

test:
	$(PY) -m pytest backend/tests -q

# Development: run these in two terminals.
dev-api:
	$(VENV)/bin/flask --app backend.app run --debug --port 5000

dev-ui:
	cd frontend && npm run dev

# Production single-server: build the SPA into backend/static, then serve.
build:
	cd frontend && npm run build

serve:
	$(PY) -m backend.app

clean:
	rm -rf backend/static frontend/dist
