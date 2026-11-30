# Backend - AI Health Assistant API

Industry-grade FastAPI backend with five-layer architecture.

## Architecture Overview

### Five-Layer Architecture

```
┌─────────────────────────────────────────┐
│     Presentation Layer (HTTP)           │
│  - Routes, schemas, dependencies        │
└────────────────┬────────────────────────┘
                 │
┌────────────────▼────────────────────────┐
│   Application Layer (Use Cases)         │
│  - Business workflows, services         │
└────────────────┬────────────────────────┘
                 │
┌────────────────▼────────────────────────┐
│    Domain Layer (Business Rules)        │
│  - Entities, value objects, interfaces  │
└────────────────┬────────────────────────┘
                 │
┌────────────────▼────────────────────────┐
│  Repository Layer (Persistence)         │
│  - Data access abstractions             │
└────────────────┬────────────────────────┘
                 │
┌────────────────▼────────────────────────┐
│   Infrastructure Layer (Technical)      │
│  - Database, Redis, config, logging     │
└─────────────────────────────────────────┘
```

### Layer Responsibilities

- **Presentation**: HTTP routes, request/response schemas, dependency injection
- **Application**: Use cases, service orchestration, business workflows
- **Domain**: Business entities, value objects, domain exceptions, interfaces
- **Repository**: Data access abstractions, persistence patterns
- **Infrastructure**: Configuration, database, cache, logging, external services

### Import Rules

- ✓ Presentation → Application → Domain → Repository → Infrastructure
- ✓ Infrastructure services are injected through interfaces
- ✗ Domain must not import FastAPI
- ✗ Domain must not import SQLAlchemy
- ✗ Application must not contain HTTP logic
- ✗ Routers must not contain business logic

## Project Structure

```
backend/
├── pyproject.toml           # Python project configuration
├── README.md                # This file
├── alembic.ini              # Alembic database migration config
├── alembic/
│   ├── env.py               # Migration environment
│   ├── script.py.mako       # Migration template
│   └── versions/            # Migration scripts
│
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application factory
│   │
│   ├── presentation/        # HTTP layer
│   │   ├── __init__.py
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── router.py    # Main router
│   │   │   └── v1/
│   │   │       ├── __init__.py
│   │   │       └── health.py
│   │   ├── schemas/         # Request/response models
│   │   │   ├── __init__.py
│   │   │   └── health.py
│   │   └── dependencies.py  # Dependency injection
│   │
│   ├── application/         # Use cases and services
│   │   ├── __init__.py
│   │   ├── common/
│   │   │   ├── __init__.py
│   │   │   ├── result.py    # Result wrapper
│   │   │   └── use_case.py  # Base use case
│   │   └── services/        # Application services
│   │       └── __init__.py
│   │
│   ├── domain/              # Business rules
│   │   ├── __init__.py
│   │   ├── entities/        # Domain entities
│   │   │   └── __init__.py
│   │   ├── value_objects/   # Value objects
│   │   │   └── __init__.py
│   │   ├── exceptions.py    # Domain exceptions
│   │   └── interfaces/      # Repository interfaces
│   │       ├── __init__.py
│   │       └── repositories.py
│   │
│   ├── repositories/        # Data access layer
│   │   ├── __init__.py
│   │   └── implementations/
│   │       └── __init__.py
│   │
│   ├── infrastructure/      # Technical layer
│   │   ├── __init__.py
│   │   ├── config/
│   │   │   ├── __init__.py
│   │   │   ├── settings.py  # Main settings
│   │   │   └── environments.py
│   │   ├── database/
│   │   │   ├── __init__.py
│   │   │   ├── base.py      # Declarative base
│   │   │   ├── session.py   # Session factory
│   │   │   └── models/
│   │   │       └── __init__.py
│   │   ├── cache/
│   │   │   ├── __init__.py
│   │   │   └── redis.py
│   │   ├── logging/
│   │   │   ├── __init__.py
│   │   │   └── setup.py
│   │   └── external/
│   │       └── __init__.py
│   │
│   └── shared/              # Cross-cutting concerns
│       ├── __init__.py
│       ├── errors/
│       │   ├── __init__.py
│       │   ├── codes.py     # Error codes
│       │   ├── exceptions.py
│       │   ├── handlers.py  # Exception handlers
│       │   └── responses.py
│       ├── constants.py
│       └── utils/
│           └── __init__.py
│
└── tests/
    ├── conftest.py          # Test configuration
    ├── unit/                # Unit tests
    └── integration/         # Integration tests
```

## Setup

### Python Environment

```bash
# Create virtual environment
python -m venv venv

# Activate
# On Linux/macOS:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"
```

### Configuration

Copy root `.env.example` to `.env`:

```bash
cp ../.env.example .env
```

Required variables:
- `APP_NAME`: Application name
- `APP_ENV`: Environment (development, staging, production)
- `DEBUG`: Debug mode
- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string
- `JWT_SECRET`: JWT signing secret
- `LOG_LEVEL`: Logging level

### Database

Initialize migrations:

```bash
alembic upgrade head
```

### Running Locally

```bash
# With auto-reload
uvicorn app.main:app --reload --app-dir .

# Production
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Quality Checks

```bash
# Linting
ruff check .

# Format check
ruff format --check .

# Type checking
mypy app

# Tests
pytest

# Coverage
pytest --cov=app
```

### Testing

```bash
# Run all tests
pytest

# Run specific file
pytest tests/unit/test_health.py

# With coverage
pytest --cov=app --cov-report=html

# Watch mode
pytest-watch
```

## Features Currently Implemented

✅ Five-layer architecture  
✅ Centralized configuration  
✅ Structured logging  
✅ Health endpoints  
✅ Error handling  
✅ Database foundation  
✅ Redis foundation  
✅ CI/CD pipeline  

## Features NOT Implemented (As Designed)

This is intentional - these will be built in separate branches:

- ❌ Database business models (User, Symptom, etc.)
- ❌ Authentication (JWT registration/login)
- ❌ Symptom analysis logic
- ❌ ML model integration
- ❌ Groq API integration
- ❌ LangChain/RAG
- ❌ Recommendations engine
- ❌ Google Maps integration
- ❌ Chatbot
- ❌ Frontend pages
- ❌ Production deployment

## Development Branch Strategy

- `main`: Stable production-ready code
- `develop`: Integration branch for features
- `project-setup`: Backend foundation (current)
- `feature/*`: Individual features

---

**Backend foundation ready for feature development!**
