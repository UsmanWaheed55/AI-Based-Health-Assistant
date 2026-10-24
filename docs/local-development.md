# Local Development Guide

## Quick Start

### 1. Clone and Setup

```bash
git clone <repository>
cd AI-Based\ Health\ Assistant
cp .env.example .env
```

### 2. Python Environment

```bash
cd backend
python -m venv venv

# Linux/macOS
source venv/bin/activate

# Windows
venv\Scripts\activate

# Install
pip install -e ".[dev]"
```

### 3. Database

```bash
# With Docker Compose (recommended)
docker compose up -d postgres redis

# Or with local PostgreSQL
createdb health_assistant
psql health_assistant -c "CREATE EXTENSION IF NOT EXISTS vector;"
```

### 4. Start Backend

```bash
# From backend/ directory
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Access at: http://127.0.0.1:8000

## Running Tests

```bash
cd backend

# All tests
pytest

# Specific file
pytest tests/unit/test_errors.py

# With coverage
pytest --cov=app --cov-report=html

# Watch mode
pytest-watch
```

## Code Quality

```bash
cd backend

# Linting
ruff check .

# Format check
ruff format --check .

# Type checking
mypy app

# Fix issues
ruff check . --fix
ruff format .
```

## Docker Compose

```bash
# Start all services
docker compose up -d

# Logs
docker compose logs -f backend

# Stop
docker compose down
```

## Database Migrations

```bash
cd backend

# Create migration
alembic revision --autogenerate -m "description"

# Apply
alembic upgrade head

# Rollback
alembic downgrade -1
```

## Environment Variables

See `.env.example` for all options:

- `APP_ENV`: development/staging/production
- `DATABASE_URL`: PostgreSQL connection
- `REDIS_URL`: Redis connection
- `JWT_SECRET`: JWT signing key
- `LOG_LEVEL`: INFO/DEBUG/WARNING/ERROR

## Common Issues

### Port Already in Use

```bash
# Find and kill process
lsof -i :8000  # macOS/Linux
netstat -ano | findstr :8000  # Windows
```

### Database Connection Error

```bash
# Test connection
psql postgresql+asyncpg://health_user:health_password@localhost:5432/health_assistant

# Check PostgreSQL running
brew services list  # macOS
systemctl status postgresql  # Linux
```

### Import Errors

```bash
# Reinstall
pip install -e ".[dev]" --force-reinstall --no-cache-dir
```

## IDE Setup

### VSCode

`.vscode/settings.json`:
```json
{
  "python.linting.ruffEnabled": true,
  "python.formatting.provider": "black",
  "[python]": {
    "editor.defaultFormatter": "charliermarsh.ruff",
    "editor.formatOnSave": true,
    "editor.codeActionsOnSave": {
      "source.organizeImports": true
    }
  }
}
```

### PyCharm

- Set Python interpreter to venv
- Enable Ruff in Settings → Tools → Python → Ruff
- Set code style to Black (4 spaces)

## Git Workflow

```bash
# Branches
git checkout develop  # Integration
git checkout project-setup  # Current (backend foundation)

# New feature
git checkout -b feature/your-feature develop

# After work
git add .
git commit -m "feat: description"
git push origin feature/your-feature

# Create PR on GitHub
```

---

**Happy coding!**
