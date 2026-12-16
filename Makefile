PYTHON := $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)
PYTEST := $(if $(wildcard .venv/bin/pytest),.venv/bin/pytest,pytest)
UVICORN := $(if $(wildcard .venv/bin/uvicorn),.venv/bin/uvicorn,uvicorn)
RUFF := $(if $(wildcard .venv/bin/ruff),.venv/bin/ruff,ruff)

.PHONY: test lint ci run docker-build docker-run

test:
	$(PYTEST) -v

lint:
	$(RUFF) check app tests

ci:
	$(RUFF) check app tests
	$(PYTHON) -m compileall -q app tests
	$(PYTEST) -v

run:
	$(UVICORN) app.main:app --host 0.0.0.0 --port 8000 --reload

docker-build:
	docker build -t invest-app .

docker-run:
	docker run --rm -p 8000:8000 invest-app
