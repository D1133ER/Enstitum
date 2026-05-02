# Enstitum - College Management System

[![Django](https://img.shields.io/badge/Django-5.1-green.svg)](https://www.djangoproject.com/)
[![Python](https://img.shields.io/badge/Python-3.13-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![CI](https://github.com/yourusername/Enstitum/actions/workflows/ci.yml/badge.svg)](https://github.com/yourusername/Enstitum/actions)
[![Coverage](https://img.shields.io/badge/Coverage-84.5%25-brightgreen.svg)](htmlcov/index.html)

A comprehensive, production-ready College Management System built with Django 5.1 and Python 3.13. Enstitum provides role-based access for HODs, Staff, and Students to manage academic operations with high security, performance, and GDPR compliance.

## 🎯 Features

### For HOD/Administrators
- **Administrative Dashboard**: Real-time stats for students, staff, and courses.
- **Role Management**: Full control over Staff and Student profiles.
- **Academic Management**: Comprehensive Course, Subject, and Session management.
- **Attendance Monitoring**: System-wide attendance reports and analytics.
- **Leave & Feedback**: Centralized processing of leave applications and user feedback.
- **Broadcasting**: Send system-wide notifications to staff and students.
- **GDPR Compliance**: Built-in tools for data portability (export) and erasure (anonymization).

### For Staff
- **Academic Control**: Manage student attendance and results for assigned subjects.
- **Profile Management**: Update personal details and manage security settings.
- **Communication**: Submit leave requests and feedback directly to HODs.
- **Push Notifications**: Integrated Firebase Cloud Messaging (FCM) for real-time alerts.

### For Students
- **Personal Dashboard**: View academic progress, attendance percentage, and results.
- **Self-Service**: Apply for leave and provide feedback via the portal.
- **Results Portal**: Access test and exam results as soon as they are published.
- **Real-time Alerts**: Receive notifications from staff and administration.

## 🛡️ Security & Architecture

### High Security Standards
- **Rate Limiting**: Protection against brute-force on login and sensitive endpoints.
- **CSP (Content Security Policy)**: Strict headers to prevent XSS and data injection.
- **Audit Logging**: Comprehensive tracking of sensitive actions (result edits, role changes).
- **Session Hardening**: Secure, HttpOnly, and short-lived session cookies.
- **Password Safety**: Advanced validation and secure hash algorithms.

### Modern Architecture
- **Service Layer**: Business logic decoupled from views for better maintainability.
- **Soft Deletes**: Data safety through logical deletion across all major models.
- **N+1 Optimization**: Aggressive use of `select_related` and `prefetch_related`.
- **Async Processing**: Celery + Redis for emails, notifications, and background tasks.
- **Frontend**: Responsive UI using Bootstrap 5.3, enhanced with HTMX and Alpine.js.

## 🏗️ Project Structure

```text
Enstitum/
├── main_app/                # Main application logic
│   ├── services/            # Service layer (Business Logic)
│   ├── views/               # Role-organized view handlers
│   ├── templates/           # Organized HTML templates
│   ├── static/              # CSS, JS, and Assets
│   └── tasks.py             # Celery async tasks
├── college_management_system/ # Project configuration
│   └── settings/            # Environment-based settings (Dev/Prod)
├── tests/                   # Robust test suite (100+ tests, 84%+ coverage)
├── docker-compose.yml       # Full stack containerization
└── Makefile                 # Development shortcuts
```

## 🚀 Quick Start & Installation

### Prerequisites
- **Python**: 3.13+
- **Database**: PostgreSQL (Production) or SQLite (Local Dev)
- **Redis**: Required for Celery/Caching
- **Docker**: Optional (for containerized setup)

### Method 1: Local Setup

1. **Clone & Enter**
   ```bash
   git clone https://github.com/yourusername/Enstitum.git
   cd Enstitum
   ```

2. **Virtual Environment & Dependencies**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Windows: .venv\Scripts\activate
   pip install -r requirements.txt -r requirements-dev.txt
   ```

3. **Environment Configuration**
   ```bash
   cp .env.example .env
   # Update DATABASE_URL to sqlite:///db.sqlite3 for local dev without Postgres
   ```

4. **Database Initialization**
   ```bash
   python manage.py migrate
   python manage.py createsuperuser  # Create the initial HOD account
   ```

5. **Run Services**
   ```bash
   # Terminal 1: Django Server
   python manage.py runserver
   
   # Terminal 2: Celery Worker (Required for emails/notifications)
   celery -A college_management_system worker -l info
   ```

### Method 2: Docker Setup (Recommended)

1. **Start Stack**
   ```bash
   docker-compose up -d
   ```

2. **Initialize Database**
   ```bash
   docker-compose exec web python manage.py migrate
   docker-compose exec web python manage.py createsuperuser
   ```
   *Access at: http://localhost:8000*

## 🛠️ Development Tools

This project includes a `Makefile` for common tasks:
- `make run`: Starts the development server.
- `make test`: Runs the full test suite with coverage report.
- `make lint`: Runs Flake8 and Mypy for code quality.
- `make format`: Automatically formats code with Black and Isort.
- `make db-up`: Starts the PostgreSQL container.

## 🧪 Testing

The project maintains a high-quality test suite using `pytest`:
```bash
pytest --cov=main_app --cov-report=term-missing
```
Currently tracking at **84.57% code coverage** with 100+ verified test cases.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---
**Status**: ✅ Production Ready | **Maintainer**: Enstitum Team
