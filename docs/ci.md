# CI/CD Pipeline

## GitHub Actions Workflow

File: `.github/workflows/ci.yml`

### Triggers

- Push to `main`, `develop`, `project-setup`
- Pull requests to `main` or `develop`

### Jobs

#### Backend Tests and Quality

1. **Checkout** - Get repository
2. **Setup Python** - Python 3.11
3. **Install** - `pip install -e ".[dev]"`
4. **Ruff Lint** - Static analysis
5. **Ruff Format** - Format check
6. **MyPy** - Type checking
7. **Database** - PostgreSQL service
8. **Redis** - Redis service
9. **Pytest** - Run tests with coverage
10. **Coverage** - Upload to Codecov

#### Frontend Tests (if exists)

If `frontend/package.json` exists:
1. **Setup Node.js** - Node 22
2. **Install** - `npm ci`
3. **Lint** - `npm run lint`

### Service Containers

**PostgreSQL**:
- Image: `pgvector/pgvector:pg16`
- User: `health_user`
- Password: `health_password`
- Database: `health_assistant`
- Port: 5432

**Redis**:
- Image: `redis:7-alpine`
- Port: 6379

### Timeouts

- Default: 10 minutes per job
- Services: 5 retries × 10 seconds

### Status Checks

All checks must pass:
- ✓ Ruff lint
- ✓ Ruff format
- ✓ MyPy types
- ✓ Pytest coverage > 80%
- ✓ No secrets detected

### Local Testing

Run CI checks locally:

```bash
cd backend

# Ruff
ruff check .

# Format
ruff format --check .

# MyPy
mypy app

# Pytest
pytest --cov=app
```

### Viewing Results

1. **GitHub** - See status on PR
2. **Codecov** - Code coverage trends
3. **Logs** - See full logs in Actions tab

### Required Branch Protections

- ✓ Status checks must pass
- ✓ Code review required (enforce later)
- ✓ Pull request required (before merge)

### No Secrets in CI

- ❌ No real API keys
- ❌ No passwords
- ❌ No credentials
- ✓ Use fake/test values

---

**Fast, reliable, automated quality checks!**
