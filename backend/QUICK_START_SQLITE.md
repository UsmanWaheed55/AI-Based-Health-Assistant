# Quick Start: SQLite Local Development

## Prerequisites
- Python 3.11+
- Dependencies installed: `pip install -r requirements.txt`

## Start the Server

```bash
cd backend
uvicorn app.main:app --reload
```

Server will start on `http://localhost:8000`

## Verify Everything Works

```bash
# In another terminal
cd backend
python test_sqlite_setup.py
```

Expected output:
```
✓ Database file exists
✓ Database is healthy
✓ User registered successfully
✓ Login successful
✓ Authenticated request successful
```

## API Endpoints

### Health Check
```bash
curl http://localhost:8000/api/v1/health/ready
```

### Register User
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePass123!",
    "full_name": "John Doe"
  }'
```

### Login
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePass123!"
  }'
```

### Get Current User (Protected)
```bash
# Replace TOKEN with the access_token from login response
curl http://localhost:8000/api/v1/users/me \
  -H "Authorization: Bearer TOKEN"
```

## Database Location

SQLite database file: `backend/local_dev.db`

To reset the database:
```bash
rm local_dev.db
# Restart the server - tables will be recreated automatically
```

## Interactive API Docs

Visit: `http://localhost:8000/docs`

Swagger UI with:
- Try-it-out functionality
- Request/response examples
- Authentication support

## Common Issues

### "No such table" errors
- Check `.env` has correct DATABASE_URL
- Ensure `local_dev.db` exists and has correct permissions
- Restart the server to trigger `init_database()`

### "Email already registered"
- Use a different email
- Or reset the database (see above)

### "Redis unavailable" in health check
- This is normal for local development
- Redis is optional, all features work without it
- Database will show "healthy" regardless

## Environment Variables

Create/update `backend/.env`:

```env
# Database (SQLite for local dev)
DATABASE_URL=sqlite+aiosqlite:///./local_dev.db
DATABASE_ECHO=false

# Security (change for production!)
JWT_SECRET=change-this-only-for-local-development
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Optional
REDIS_URL=redis://localhost:6379/0
GROQ_API_KEY=
GOOGLE_MAPS_API_KEY=
```

## Production Migration

To switch to PostgreSQL:

1. Update `.env`:
   ```env
   DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/dbname
   ```

2. Restart server - same code works!

No schema changes needed - type conversion is automatic.

## Need Help?

- Check logs: Server terminal shows detailed error messages
- Run test: `python test_sqlite_setup.py` for diagnostics
- API docs: `http://localhost:8000/docs` for endpoint details
- Summary: See `SQLITE_FIXES_SUMMARY.md` for technical details
