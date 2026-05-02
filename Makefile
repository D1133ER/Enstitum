.PHONY: help install dev-install migrate run test lint format clean \
        db-up db-down db-logs db-shell

# Detect compose command: prefer 'podman compose' if podman is available, else docker-compose
COMPOSE := $(shell command -v podman >/dev/null 2>&1 && echo "podman compose" || echo "docker-compose")

help:
	@echo "Available commands:"
	@echo "  install      - Install production dependencies"
	@echo "  dev-install  - Install development dependencies"
	@echo "  migrate      - Run database migrations"
	@echo "  run          - Run development server"
	@echo "  test         - Run tests"
	@echo "  lint         - Run linters"
	@echo "  format       - Format code"
	@echo "  clean        - Clean up cache files"
	@echo ""
	@echo "Database (Docker/Podman):"
	@echo "  db-up        - Start PostgreSQL container in background"
	@echo "  db-down      - Stop and remove PostgreSQL container"
	@echo "  db-logs      - Tail PostgreSQL container logs"
	@echo "  db-shell     - Open psql shell inside the DB container"

install:
	pip install -r requirements.txt

dev-install: install
	pip install -r requirements-dev.txt

migrate:
	python manage.py migrate

run:
	python manage.py runserver

test:
	pytest

lint:
	flake8 main_app college_management_system
	mypy main_app

format:
	black main_app college_management_system
	isort main_app college_management_system

clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +

db-up:
	$(COMPOSE) up -d db

db-down:
	$(COMPOSE) down db

db-logs:
	$(COMPOSE) logs -f db

db-shell:
	$(COMPOSE) exec db psql -U enstitum enstitum
