PYTHON ?= python
PIP ?= python -m pip
BACKEND := backend
FRONTEND := frontend

.PHONY: up down logs migrate seed reset-demo-repos backend-test backend-lint backend-typecheck frontend-install frontend-typecheck frontend-build demo-agent-checkout demo-agent-fastapi evals quality-gate security-scan secret-scan openai-smoke verify

up:
	docker compose up --build

down:
	docker compose down

logs:
	docker compose logs -f

migrate:
	cd $(BACKEND) && alembic upgrade head

seed:
	cd $(BACKEND) && $(PYTHON) -m app.db.seed

reset-demo-repos:
	bash scripts/reset-demo-repos.sh

reset-demo-repos-windows:
	powershell -ExecutionPolicy Bypass -File scripts/reset-demo-repos.ps1

backend-test:
	cd $(BACKEND) && $(PYTHON) -m pytest

backend-lint:
	cd $(BACKEND) && ruff check .

backend-typecheck:
	cd $(BACKEND) && mypy app

frontend-install:
	cd $(FRONTEND) && npm install

frontend-typecheck:
	cd $(FRONTEND) && npm run typecheck

frontend-build:
	cd $(FRONTEND) && npm run build

demo-agent-checkout:
	cd $(BACKEND) && $(PYTHON) -m app.evals.demo checkout

demo-agent-fastapi:
	cd $(BACKEND) && $(PYTHON) -m app.evals.demo fastapi

evals:
	cd $(BACKEND) && $(PYTHON) -m app.evals.runner

quality-gate:
	bash scripts/run-quality-gate.sh

secret-scan:
	cd $(BACKEND) && $(PYTHON) -m app.security.secret_scan_cli .. 

security-scan: secret-scan
	cd $(BACKEND) && $(PYTHON) -m app.security.local_security_scan ..

openai-smoke:
	cd $(BACKEND) && $(PYTHON) -m app.agents.openai_smoke

verify: backend-lint backend-typecheck backend-test frontend-typecheck frontend-build demo-agent-checkout evals security-scan quality-gate
