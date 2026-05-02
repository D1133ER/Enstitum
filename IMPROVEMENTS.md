# Enstitum - College Management System

A Django-based college management system with role-based access for HOD, Staff, and Students.

## Recent Improvements

This project has been refactored with real-world best practices:

### 1. Settings Configuration
- **Before**: Single `settings.py` with mixed dev/prod config
- **After**: Split into `settings/` package:
  - `base.py` - Shared configuration
  - `development.py` - Development-specific settings
  - `production.py` - Production settings with security checks
- Environment-based switching via `ENVIRONMENT` variable

### 2. Project Structure
- **Views**: Reorganized into `main_app/views/` package:
  - `base.py` - Authentication and common views
  - `hod.py` - HOD/Admin views
  - `staff.py` - Staff views
  - `student.py` - Student views
  - `edit_result.py` - Result editing view
- **Signals**: Moved from `models.py` to dedicated `signals.py`
- **Logging**: Configured with file and console handlers

### 3. Security Improvements
- SECRET_KEY validation in production
- DEBUG flag properly controlled via environment
- ALLOWED_HOSTS validation in production
- Secure cookies and SSL redirect in production

### 4. Code Quality
- **Models**: Added docstrings, type hints, validators
  - `StudentResult` has MinValueValidator/MaxValueValidator (0-100)
  - Status fields use proper choices
  - Meta classes for unique_together constraints
- **Type Hints**: Added to CustomUserManager methods
- **Imports**: Standardized to absolute imports

### 5. Developer Experience
- **Makefile**: Common tasks (`make install`, `make test`, `make lint`, etc.)
- **Requirements**: Split into:
  - `requirements.txt` - Base dependencies
  - `requirements-prod.txt` - Pinned production deps
  - `requirements-dev.txt` - Development tools (black, flake8, mypy, pytest)
- **pyproject.toml**: Configuration for black, isort, mypy, pytest
- **.env.example**: Documented environment variables

## Setup

1. Copy `.env.example` to `.env` and configure:
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

2. Install dependencies:
   ```bash
   # Production
   make install
   
   # Development (includes dev tools)
   make dev-install
   ```

3. Run migrations:
   ```bash
   make migrate
   ```

4. Start development server:
   ```bash
   make run
   # or
   python manage.py runserver
   ```

## Development

### Code Quality
```bash
# Format code
make format

# Run linters
make lint

# Run tests
make test
```

### Docker
```bash
# Start with MySQL
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

## Project Structure

```
Enstitum/
├── college_management_system/
│   ├── settings/
│   │   ├── __init__.py      # Environment-based selector
│   │   ├── base.py          # Shared settings
│   │   ├── development.py   # Dev settings
│   │   └── production.py   # Prod settings with security
│   ├── urls.py
│   └── wsgi.py
├── main_app/
│   ├── views/               # Organized views package
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── hod.py
│   │   ├── staff.py
│   │   ├── student.py
│   │   └── edit_result.py
│   ├── models.py            # Clean models with type hints
│   ├── signals.py           # Signal handlers
│   ├── forms.py
│   ├── urls.py
│   └── ...
├── requirements.txt
├── requirements-prod.txt
├── requirements-dev.txt
├── Makefile
├── pyproject.toml
├── docker-compose.yml
└── .env.example
```

## Environment Variables

See `.env.example` for all available configuration options.

Key variables:
- `ENVIRONMENT`: `development` or `production`
- `SECRET_KEY`: Django secret key (required in production)
- `DEBUG`: `True` or `False`
- `DATABASE_URL`: For production MySQL (optional, uses SQLite in dev)

## License

[Add your license here]
