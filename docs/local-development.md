# Local Development Guide

This guide covers setting up the AI Health Assistant for local development.

## Prerequisites

- **Python 3.11+**: Download from [python.org](https://www.python.org)
- **Node.js 22+**: Download from [nodejs.org](https://nodejs.org)
- **Docker & Docker Compose**: Download from [docker.com](https://www.docker.com)
- **Git**: Download from [git-scm.com](https://git-scm.com)
- **PostgreSQL 16** (optional, if running locally without Docker)
- **Redis 7** (optional, if running locally without Docker)

## Option 1: Development with Docker Compose (Recommended)

### 1. Clone and Setup

```bash
git clone <repository-url>
cd "AI-Based Health Assistant"
cp .env.example .env
```

### 2. Configure Environment

Edit `.env` and add required API keys:

```env
APP_ENV=development
DATABASE_URL=postgresql+asyncpg://health_user:health_password@postgres:5432/health_assistant
REDIS_URL=redis://redis:6379/0
JWT_SECRET=your-secret-key-change-this
CORS_ORIGINS=http://localhost:3000,http://localhost:8000
GROQ_API_KEY=your-groq-api-key-here
GROQ_MODEL=mixtral-8x7b-32768
GOOGLE_MAPS_API_KEY=your-google-maps-key-here
MODEL_PATH=ml/artifacts/health_model.joblib
LOG_LEVEL=INFO
```

### 3. Start Services

```bash
# Start all services (PostgreSQL, Redis, Backend, Frontend)
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### 4. Initialize Database

```bash
# Run migrations
docker-compose exec backend alembic upgrade head

# Verify database connection
docker-compose exec postgres psql -U health_user -d health_assistant -c "SELECT extname FROM pg_extension WHERE extname = 'vector';"
```

### 5. Access Services

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Option 2: Local Development (Without Docker)

### Backend Setup

#### 1. Python Environment

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Linux/macOS:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

#### 2. Database Setup

```bash
# Install PostgreSQL locally or use a managed service
# Create database and user:
createdb health_assistant
psql health_assistant -c "CREATE USER health_user WITH PASSWORD 'health_password';"
psql health_assistant -c "ALTER USER health_user CREATEDB;"

# Enable pgvector extension:
psql health_assistant -c "CREATE EXTENSION IF NOT EXISTS vector;"
```

#### 3. Redis Setup

```bash
# On macOS (using Homebrew):
brew install redis
brew services start redis

# On Linux (Ubuntu/Debian):
sudo apt-get install redis-server
sudo systemctl start redis-server

# On Windows:
# Download from: https://github.com/microsoftarchive/redis/releases
# Or use WSL with Linux commands above
```

#### 4. Run Migrations

```bash
cd backend

# Ensure .env is configured with local database URL:
# DATABASE_URL=postgresql+asyncpg://health_user:health_password@localhost:5432/health_assistant

# Run migrations
alembic upgrade head

# Verify migration
alembic current
```

#### 5. Start Backend Server

```bash
cd backend

# Run with auto-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Backend will be available at: http://localhost:8000
```

### Frontend Setup

#### 1. Install Dependencies

```bash
cd frontend
npm install
```

#### 2. Environment Configuration

Create `.env.local` in the frontend directory:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

#### 3. Start Development Server

```bash
cd frontend
npm run dev

# Frontend will be available at: http://localhost:3000
```

## Development Workflow

### Working on Backend

1. **Create a feature branch:**
   ```bash
   git checkout -b feature/symptom-analysis
   ```

2. **Activate virtual environment:**
   ```bash
   cd backend
   source venv/bin/activate  # Linux/macOS
   # or
   venv\Scripts\activate  # Windows
   ```

3. **Run tests:**
   ```bash
   pytest
   pytest -v  # Verbose
   pytest -s  # Show print statements
   pytest tests/test_health.py  # Specific test file
   ```

4. **Format and lint code:**
   ```bash
   # Format with black
   black app/

   # Lint with ruff
   ruff check app/ --fix
   ```

5. **Create database migration (if schema changes):**
   ```bash
   alembic revision --autogenerate -m "add user_preferences table"
   alembic upgrade head
   ```

6. **Commit and push:**
   ```bash
   git add .
   git commit -m "feat: add symptom analysis endpoint"
   git push origin feature/symptom-analysis
   ```

### Working on Frontend

1. **Create a feature branch:**
   ```bash
   git checkout -b feature/symptom-form
   ```

2. **Install dependencies (if needed):**
   ```bash
   cd frontend
   npm install
   ```

3. **Run tests:**
   ```bash
   npm test
   npm run test:watch
   ```

4. **Lint and format:**
   ```bash
   npm run lint
   npm run lint:fix
   npm run format
   ```

5. **Build for production:**
   ```bash
   npm run build
   npm start
   ```

6. **Commit and push:**
   ```bash
   git add .
   git commit -m "feat: add symptom input form"
   git push origin feature/symptom-form
   ```

## Common Development Tasks

### Reset Database

```bash
# With Docker:
docker-compose down -v
docker-compose up -d
docker-compose exec backend alembic upgrade head

# Without Docker (PostgreSQL):
dropdb health_assistant
createdb health_assistant
psql health_assistant -c "CREATE EXTENSION IF NOT EXISTS vector;"
alembic upgrade head
```

### View Database

```bash
# With Docker:
docker-compose exec postgres psql -U health_user -d health_assistant

# Without Docker:
psql -U health_user -d health_assistant
```

### Clear Redis Cache

```bash
# With Docker:
docker-compose exec redis redis-cli FLUSHALL

# Without Docker:
redis-cli FLUSHALL
```

### View Logs

```bash
# Backend logs (with Docker):
docker-compose logs -f backend

# Frontend logs (with Docker):
docker-compose logs -f frontend

# All logs:
docker-compose logs -f
```

### Stop and Clean Up

```bash
# Keep data volumes:
docker-compose down

# Remove all data (fresh start):
docker-compose down -v

# Remove containers and images:
docker-compose down -v --rmi all
```

## Debugging

### Backend Debugging

1. **Add breakpoints in VSCode:**
   - Install Python extension
   - Set breakpoints in code
   - Run with debugger: `python -m pdb app/main.py`

2. **Enhanced logging:**
   ```python
   import logging
   logger = logging.getLogger(__name__)
   logger.debug("Debug message")
   logger.info("Info message")
   logger.error("Error message")
   ```

3. **Check API responses:**
   ```bash
   # Test health endpoint
   curl http://localhost:8000/health

   # Test with authentication
   curl -H "Authorization: Bearer <token>" http://localhost:8000/users/me
   ```

### Frontend Debugging

1. **React DevTools:**
   - Install [React Developer Tools](https://react-devtools-tutorial.vercel.app/)
   - Inspect components and props

2. **Browser DevTools:**
   - F12 or Ctrl+Shift+I
   - Network tab to inspect API calls
   - Console tab for JavaScript errors

3. **Next.js Debugging:**
   - Add `debugger;` statement in code
   - Run with: `node --inspect-brk ./node_modules/.bin/next dev`

## Testing

### Backend Tests

```bash
cd backend

# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test
pytest tests/test_health.py::test_health_endpoint

# Run in watch mode
pytest-watch
```

### Frontend Tests

```bash
cd frontend

# Run all tests
npm test

# Run with coverage
npm run test:coverage

# Run in watch mode
npm test -- --watch
```

## Performance Testing

### Backend Load Testing

```bash
# Install Apache Bench or use ab
ab -n 1000 -c 10 http://localhost:8000/health

# Or use wrk
wrk -t12 -c400 -d30s http://localhost:8000/health
```

### Frontend Build Analysis

```bash
cd frontend
npm run build
npm run analyze
```

## Environment Variables Reference

### Backend (.env)

| Variable | Description | Example |
|----------|-------------|---------|
| `APP_ENV` | Environment type | development/staging/production |
| `DATABASE_URL` | PostgreSQL connection | postgresql+asyncpg://user:pass@host:5432/db |
| `REDIS_URL` | Redis connection | redis://localhost:6379/0 |
| `JWT_SECRET` | JWT signing secret | your-secret-key |
| `CORS_ORIGINS` | Allowed origins | http://localhost:3000 |
| `GROQ_API_KEY` | Groq LLM API key | your-api-key |
| `GROQ_MODEL` | Groq model name | mixtral-8x7b-32768 |
| `GOOGLE_MAPS_API_KEY` | Google Maps API key | your-api-key |
| `MODEL_PATH` | ML model path | ml/artifacts/health_model.joblib |
| `LOG_LEVEL` | Logging level | INFO/DEBUG/WARNING/ERROR |

### Frontend (.env.local)

| Variable | Description | Example |
|----------|-------------|---------|
| `NEXT_PUBLIC_API_URL` | Backend API URL | http://localhost:8000 |

## Troubleshooting

### Port Already in Use

```bash
# Find process using port
lsof -i :8000  # Linux/macOS
netstat -ano | findstr :8000  # Windows

# Kill process
kill -9 <PID>  # Linux/macOS
taskkill /PID <PID> /F  # Windows
```

### Database Connection Error

```bash
# Test connection
psql postgresql+asyncpg://health_user:health_password@localhost:5432/health_assistant

# Check PostgreSQL is running
sudo systemctl status postgresql  # Linux
brew services list  # macOS
```

### Redis Connection Error

```bash
# Test Redis connection
redis-cli ping

# Check Redis is running
sudo systemctl status redis-server  # Linux
brew services list  # macOS
```

### Module Import Errors

```bash
# Reinstall dependencies
cd backend
pip install -r requirements.txt --force-reinstall

# Clear Python cache
find . -type d -name __pycache__ -exec rm -r {} +
find . -type f -name "*.pyc" -delete
```

## Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Next.js Documentation](https://nextjs.org/docs)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Docker Documentation](https://docs.docker.com/)
