# Backend Architecture - Five-Layer Pattern

## Overview

The backend implements a **five-layer clean architecture** pattern to ensure:
- Clear separation of concerns
- Testability
- Maintainability
- Scalability
- Domain-driven design

## Five Layers

### 1. **Presentation Layer** (`app/presentation/`)

**Responsibility**: HTTP API surface

**Contains**:
- `api/`: HTTP routes and routers
- `schemas/`: Pydantic request/response models
- `dependencies.py`: FastAPI dependency injection

**Rules**:
- No business logic
- Maps HTTP requests to application use cases
- Validates HTTP inputs only
- Returns HTTP responses

**Example**:
```python
@router.get("/api/v1/health")
async def get_health(db: AsyncSession = Depends(get_database)):
    # Call application service, return response
    pass
```

### 2. **Application Layer** (`app/application/`)

**Responsibility**: Use cases and application workflows

**Contains**:
- `services/`: Application services
- `common/`: Result wrappers, base use case

**Rules**:
- Pure business workflows
- No HTTP logic
- No database queries directly
- Uses repository interfaces
- Can be used by CLI, async workers, etc.

**Example**:
```python
class HealthService:
    def __init__(self, db: AsyncSession, cache: Redis):
        self.db = db
        self.cache = cache
    
    async def check_system_health(self):
        # Orchestrate health checks
        pass
```

### 3. **Domain Layer** (`app/domain/`)

**Responsibility**: Business rules and entities

**Contains**:
- `entities/`: Domain entities
- `value_objects/`: Immutable value objects
- `interfaces/`: Repository and service interfaces
- `exceptions.py`: Domain-specific exceptions

**Rules**:
- ✗ NO FastAPI imports
- ✗ NO SQLAlchemy imports
- ✓ Pure Python business logic
- ✓ Framework-agnostic
- ✓ Interfaces for dependencies

**Example**:
```python
class Health:
    """Domain entity."""
    
    def __init__(self, status: str, service: str):
        self.status = status
        self.service = service
    
    def is_healthy(self) -> bool:
        return self.status == "ok"
```

### 4. **Repository Layer** (`app/repositories/`)

**Responsibility**: Data access abstraction

**Contains**:
- `implementations/`: SQLAlchemy implementations of interfaces

**Rules**:
- Implements domain repository interfaces
- Only place database queries happen
- Returns domain entities or values

**Example**:
```python
class HealthRepository(IHealthRepository):
    async def get_status(self) -> Health:
        # Database query
        pass
```

### 5. **Infrastructure Layer** (`app/infrastructure/`)

**Responsibility**: Technical implementation details

**Contains**:
- `config/`: Settings and environment configuration
- `database/`: Database engine, session, base
- `cache/`: Redis and caching
- `logging/`: Structured logging
- `external/`: External service clients

**Rules**:
- Configures and manages all external systems
- Framework-specific implementations
- Passed to layers through interfaces

## Dependency Flow

```
Presentation → Application → Domain ← Repository ← Infrastructure
                                ↓           ↓
                            Interfaces  Implementations
```

**Key Rule**: Dependencies flow INWARD. Inner layers never import outer layers.

### Import Examples

✓ **Correct**:
```python
# Presentation uses Application
from app.application.services import HealthService

# Application uses Domain interfaces
from app.domain.interfaces import IHealthRepository

# Repository implements Domain interface
from app.domain.interfaces import IHealthRepository
```

✗ **Wrong**:
```python
# Domain imports FastAPI (outer layer)
from fastapi import Depends  # ✗ NEVER

# Domain imports SQLAlchemy models (outer layer)
from sqlalchemy import Column  # ✗ NEVER

# Application imports HTTP (outer layer)
from fastapi import Request  # ✗ NEVER
```

## Configuration Management

- **Centralized**: `app/infrastructure/config/settings.py`
- **Typed**: Pydantic Settings
- **Environment**: `.env` file (not committed)
- **Overrides**: Environment variables

```python
from app.infrastructure.config.settings import get_settings

settings = get_settings()
print(settings.database_url)  # From .env or environment
```

## Error Handling

- **Centralized**: `app/shared/errors/`
- **Global handlers**: `handlers.py`
- **Error codes**: `codes.py`
- **Exceptions**: `exceptions.py`

Flow:
1. Presentation layer catches validation errors
2. Application layer throws domain exceptions
3. Domain layer throws business rule violations
4. Global handlers catch everything
5. Safe responses returned to clients

## Logging

- **Structured**: JSON format
- **Centralized**: `app/infrastructure/logging/setup.py`
- **Levels**: INFO, DEBUG, WARNING, ERROR
- **No secrets**: Request IDs, no passwords/keys

## Testing

**Unit Tests** (`tests/unit/`):
- Domain entities
- Application services
- Repository implementations
- Error handlers

**Integration Tests** (`tests/integration/`):
- Full flows with real database
- Redis integration
- API endpoints

## Health Checks

- **Basic**: `GET /health` (liveness)
- **Readiness**: `GET /api/v1/health/ready` (dependencies)

## What's NOT Here

This branch implements ONLY foundation:

- ❌ User models
- ❌ Authentication
- ❌ Symptom analysis logic
- ❌ ML predictions
- ❌ Groq integration
- ❌ Recommendations
- ❌ Google Maps

These will be built in feature branches following this same architecture.

## Next Steps

1. **Feature branches** for new domains:
   - `feature/auth` - Authentication layer
   - `feature/symptoms` - Symptom analysis
   - `feature/recommendations` - Recommendations
   - etc.

2. **Add new domains** following the same five-layer pattern

3. **Maintain separation** - Each domain has its own:
   - Presentation API routes
   - Application services
   - Domain entities
   - Repository implementations
   - Infrastructure (if needed)

---

**The architecture is ready for feature development!**
