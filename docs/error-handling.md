# Error Handling Guide

## Error Response Format

All errors follow this standard format:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request validation failed",
    "details": {
      "field": "email",
      "reason": "Invalid format"
    },
    "request_id": "req-abc-123",
    "timestamp": "2024-01-15T10:30:00Z"
  }
}
```

## Error Codes

| Code | HTTP Status | Meaning |
|------|-------------|---------|
| `VALIDATION_ERROR` | 422 | Request validation failed |
| `NOT_FOUND` | 404 | Resource not found |
| `UNAUTHORIZED` | 401 | Authentication required |
| `FORBIDDEN` | 403 | Access forbidden |
| `CONFLICT` | 409 | Resource conflict |
| `DATABASE_ERROR` | 500 | Database error |
| `EXTERNAL_SERVICE_ERROR` | 503 | External service failed |
| `INTERNAL_ERROR` | 500 | Unexpected error |

## Throwing Errors

### Validation

```python
from app.shared.errors.exceptions import ValidationException

raise ValidationException(
    message="Invalid email format",
    details={"field": "email"}
)
```

### Not Found

```python
from app.shared.errors.exceptions import NotFoundException

raise NotFoundException(
    message="User not found",
    details={"user_id": user_id}
)
```

### Domain Exception

```python
from app.shared.errors.exceptions import DomainException
from app.shared.errors.codes import ErrorCode

raise DomainException(
    code=ErrorCode.CONFLICT,
    message="Email already registered",
    details={"email": email}
)
```

## Error Handling Flow

1. **Validation Layer** (Presentation)
   - Pydantic validates input
   - ValidationException caught
   - 422 response with field errors

2. **Application Layer**
   - Business logic validation
   - Throws ValidationException or ApplicationException
   - Handled by global handler
   - Appropriate status code response

3. **Domain Layer**
   - Domain rules enforce
   - Throws DomainException
   - Business meaning preserved

4. **Infrastructure Layer**
   - DatabaseException
   - ExternalServiceException
   - Logged with full details

5. **Global Handlers**
   - Catches all exceptions
   - Logs with request ID
   - Returns safe response
   - No stack traces to client (production)

## Logging

Errors logged with full context:
- Request ID
- User info (if available)
- Full stack trace (server only)
- Internal error code

Production: Stack traces NOT sent to clients.

## Best Practices

✓ **Throw specific exceptions**
```python
raise ValidationException("Invalid input")
```

✗ **Don't raise generic exceptions**
```python
raise Exception("Error")  # ✗
```

✓ **Include relevant details**
```python
raise NotFoundException(
    details={"user_id": user_id}
)
```

✗ **Never include secrets in details**
```python
# ✗ WRONG - Don't log passwords
details={"password": password}
```

✓ **Log server-side, respond safely**
```python
logger.error("Failed auth", extra={...}, exc_info=exc)
raise UnauthorizedException("Invalid credentials")
```

---

**All errors are safe, structured, and traceable.**
