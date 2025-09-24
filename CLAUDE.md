# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Django server that wraps django-import-export functionality to provide import/export capabilities via a web interface and REST API. The project uses Django 5.1.2 with Django REST Framework for API endpoints and django-htmx for interactive frontend components.

## Development Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements/base.txt
python manage.py migrate
python manage.py runserver
```

## Core Architecture

### Django Apps Structure
- **`server/core/`** - Main import/export logic, models (`Import`), tasks, and core views
- **`server/users/`** - Custom user model and authentication
- **`server/importapi/`** - REST API endpoints for import operations
- **`example/`** - Example models (`Book`, `Author`, `Category`) for testing import/export

### Key Models
- **`core.models.Import`** - Tracks import jobs with status workflow: RECEIVED → UPLOADED → SUBMITTED → PROCESSING → COMPLETED/FAILED
- **`example.models.Book/Author/Category`** - Demo models with natural key support for import/export testing

### Task System
The project uses `django-tasks` with configurable backends:
- **Celery backend** (when `CELERY_BROKER` env var is set) - for production with Redis
- **Immediate backend** (default) - for development, executes tasks synchronously

### Import Workflow
1. Files uploaded via `MultiImportView` API endpoint
2. `Import` instances created with UPLOADED status
3. Tasks queued via `import_task` (in `server/core/tasks.py`)
4. Only one import processes at a time (controlled by status checks)
5. Progress tracked through status transitions

## Common Development Commands

### Django Management
```bash
python manage.py runserver          # Start development server
python manage.py migrate            # Apply database migrations
python manage.py makemigrations     # Create new migrations
python manage.py shell_plus         # Enhanced Django shell (django_extensions)
python manage.py collectstatic      # Collect static files
```

### Database
- **SQLite** (default) - for local development
- **PostgreSQL** - when Docker environment variables are set (`DB_HOST`, `DB_NAME`, etc.)

### Code Quality
```bash
pre-commit run --all-files          # Run all pre-commit hooks
black .                             # Format code
isort .                             # Sort imports
flake8                              # Lint code
```

Pre-commit hooks are configured with: black, isort, flake8, pyupgrade, django-upgrade, and djhtml.

### Testing
Test files are located in `tests/exports/` directory containing sample CSV files for testing import functionality.

## Configuration Notes

- Settings located in `config/settings/base.py`
- Uses `config.settings.base` as default Django settings module
- Static files served from `server/static/` directory
- Media files uploaded to `uploads/` (local) or `/home/app/media` (Docker)
- Custom logging configuration for `core`, `importapi`, and `import_export` modules

## API Structure

- **Import API**: `/` (from `importapi.urls`)
- **Core views**: `/` (from `core.urls`)
- **Admin**: `/admin/`

The REST API uses MultiPartParser for file uploads and returns HTMX-compatible responses with client events.
