.PHONY: install dev-backend dev-frontend lint format test evals check data

install:            ## Install backend and frontend dependencies
	cd backend && uv sync
	cd frontend && npm install

dev-backend:        ## Run FastAPI with reload on :8000
	cd backend && SDC_DEBUG=true uv run sdc-api

dev-frontend:       ## Run Vite dev server on :5173 (proxies /api -> :8000)
	cd frontend && npm run dev

lint:               ## Lint both sides
	cd backend && uv run ruff check . ../evals && uv run ruff format --check . ../evals
	cd frontend && npm run lint && npm run typecheck

format:             ## Auto-format / auto-fix backend and evals
	cd backend && uv run ruff format . ../evals && uv run ruff check --fix . ../evals

test:               ## Run all tests
	cd backend && uv run pytest
	cd frontend && npm test

evals:              ## Offline evals (golden set validation for now; a CI gate from Sprint 4)
	cd backend && uv run python ../evals/run_evals.py

data:               ## Regenerate the synthetic data pack (trades, SSI, breaks); seeded, deterministic
	python3 scripts/generate_synthetic_data.py --seed 42

check: lint test evals  ## Lint + test + evals (use before committing / in CI)
