# Enstitum - College Management System

## Project Overview
Enstitum is a modern, production-ready College Management System built with Django 5.2 and Python 3.13. It features role-based access for HODs, Staff, and Students.

## Technical Stack
- **Backend:** Django 5.2, Python 3.13, PostgreSQL (Production) / SQLite (Fallback)
- **Frontend:** HTMX, Alpine.js, Bootstrap 5.3
- **Async Tasks:** Celery + Redis
- **Security:** CSP, Rate limiting, Audit logging (django-auditlog)
- **Monitoring:** Sentry, Prometheus

## Development Guidelines
- **Python Version:** Use Python 3.13+.
- **Virtual Environment:** Always use the `.venv` directory.
- **Settings:** Environment-based settings in `college_management_system/settings/`.
- **Database:** Development defaults to PostgreSQL via Docker (configured in `.env`). To use SQLite, update `DATABASE_URL` in `.env` to `sqlite:///db.sqlite3`.
- **Code Style:** Follow PEP 8. Use `black`, `isort`, and `flake8` for formatting and linting.
- **Testing:** Use `pytest`. Aim for 80%+ coverage.
- **Security:** All new views must respect role-based access and rate limits where applicable.

## Architecture Patterns
- **Service Layer:** Use `main_app/services/` for business logic to keep views thin.
- **Soft Deletes:** Most models support soft deletion via `is_active` and `deleted_at`.
- **Async Tasks:** Use Celery for emails, notifications, and long-running tasks.
- **Audit Logging:** Sensitive actions should be logged using `auditlog`.

## Key Commands
- **Run Server:** `./.venv/bin/python manage.py runserver`
- **Run Tests:** `./.venv/bin/pytest`
- **Migrations:** `./.venv/bin/python manage.py migrate`
- **Linting:** `./.venv/bin/flake8 main_app`
- **Type Checking:** `./.venv/bin/mypy main_app`

## Documentation
- `README.md`: Main project documentation.
- `IMPROVEMENTS.md`: Details of recent architectural and security enhancements.
