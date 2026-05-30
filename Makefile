.PHONY: help setup install clean test format lint start-backend start-frontend dev

help:
	@echo "Organization Simulator - Available Commands"
	@echo "==========================================="
	@echo "setup           - Initial environment setup"
	@echo "install         - Install dependencies"
	@echo "dev             - Start both backend and frontend (development)"
	@echo "start-backend   - Start FastAPI backend server"
	@echo "start-frontend  - Start React frontend"
	@echo "clean           - Remove generated files and simulations"
	@echo "test            - Run tests"
	@echo "format          - Format code with black"
	@echo "lint            - Lint code with ruff"
	@echo ""

setup:
	@./scripts/quickstart.sh

install:
	pip install -r requirements.txt
	cd dashboard && npm install

start-backend:
	python -m uvicorn dashboard.server:app --host 0.0.0.0 --port 8080 --reload

start-frontend:
	cd dashboard && npm start

dev:
	@echo "Starting backend and frontend..."
	@echo "Backend: http://localhost:8080"
	@echo "Frontend: http://localhost:3000"
	@echo ""
	@echo "Run in separate terminals:"
	@echo "  Terminal 1: make start-backend"
	@echo "  Terminal 2: make start-frontend"

clean:
	@echo "Cleaning up..."
	@rm -rf simulations/*/
	@rm -rf **/__pycache__
	@rm -rf **/*.pyc
	@rm -rf .pytest_cache
	@rm -rf *.egg-info
	@rm -rf logs/*.log
	@echo "✓ Cleaned"

test:
	pytest tests/ -v

format:
	black simulator/ dashboard/

lint:
	ruff check simulator/ dashboard/
