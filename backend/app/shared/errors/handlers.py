"""Global exception handlers for FastAPI."""

import logging
import uuid
from collections.abc import Callable
from typing import Any, cast

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from app.shared.errors.codes import ErrorCode
from app.shared.errors.exceptions import ApplicationError
from app.shared.errors.responses import ErrorDetails, ErrorResponse

logger = logging.getLogger(__name__)


def get_or_create_request_id(request: Request) -> str:
    """Get or create request ID."""
    request_id = request.headers.get("X-Request-ID")
    if not request_id:
        request_id = str(uuid.uuid4())
    return request_id


def create_error_response(
    code: ErrorCode,
    message: str,
    details: dict[str, Any],
    request_id: str,
    status_code: int,
) -> tuple[ErrorResponse, int]:
    """Create standard error response."""
    error_details = ErrorDetails(
        code=code,
        message=message,
        details=details,
        request_id=request_id,
    )
    return ErrorResponse(error=error_details), status_code


async def application_exception_handler(
    request: Request,
    exc: ApplicationError,
) -> JSONResponse:
    """Handle application exceptions."""
    request_id = get_or_create_request_id(request)

    # Log with full context
    logger.error(
        f"Application error: {exc.code}",
        extra={
            "request_id": request_id,
            "code": exc.code,
            "message": exc.message,
            "details": exc.details,
        },
    )

    error_response, status_code = create_error_response(
        code=exc.code,
        message=exc.message,
        details=exc.details,
        request_id=request_id,
        status_code=status.HTTP_400_BAD_REQUEST,
    )

    response = JSONResponse(
        status_code=status_code,
        content=error_response.model_dump(mode="json"),
    )
    
    # Add CORS headers for error responses
    origin = request.headers.get("origin")
    if origin:
        response.headers["Access-Control-Allow-Origin"] = "*"
        response.headers["Access-Control-Allow-Credentials"] = "true"
        response.headers["Access-Control-Allow-Methods"] = "*"
        response.headers["Access-Control-Allow-Headers"] = "*"
    
    return response


async def validation_error_handler(
    request: Request,
    exc: ValidationError,
) -> JSONResponse:
    """Handle Pydantic validation errors."""
    request_id = get_or_create_request_id(request)

    details = {}
    for error in exc.errors():
        field = ".".join(str(loc) for loc in error["loc"][1:])
        details[field] = error["msg"]

    logger.warning(
        "Validation error",
        extra={
            "request_id": request_id,
            "errors": details,
        },
    )

    error_response, _ = create_error_response(
        code=ErrorCode.VALIDATION_ERROR,
        message="Request validation failed",
        details=details,
        request_id=request_id,
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
    )

    response = JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=error_response.model_dump(mode="json"),
    )
    
    # Add CORS headers for error responses
    origin = request.headers.get("origin")
    if origin:
        response.headers["Access-Control-Allow-Origin"] = "*"
        response.headers["Access-Control-Allow-Credentials"] = "true"
        response.headers["Access-Control-Allow-Methods"] = "*"
        response.headers["Access-Control-Allow-Headers"] = "*"
    
    return response


async def general_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    """Handle unexpected exceptions."""
    request_id = get_or_create_request_id(request)

    logger.error(
        f"Unexpected error: {type(exc).__name__}: {str(exc)}",
        extra={"request_id": request_id},
        exc_info=exc,
    )

    # Never expose internal error details in production
    message = "An internal error occurred"

    error_response, _ = create_error_response(
        code=ErrorCode.INTERNAL_ERROR,
        message=message,
        details={},
        request_id=request_id,
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )

    # Create response with CORS headers
    response = JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error_response.model_dump(mode="json"),
    )
    
    # Add CORS headers manually for error responses
    origin = request.headers.get("origin")
    if origin:
        response.headers["Access-Control-Allow-Origin"] = "*"  # Allow all for now
        response.headers["Access-Control-Allow-Credentials"] = "true"
        response.headers["Access-Control-Allow-Methods"] = "*"
        response.headers["Access-Control-Allow-Headers"] = "*"
    
    return response


def register_exception_handlers(app: FastAPI) -> None:
    """Register all exception handlers with FastAPI app."""
    app.add_exception_handler(
        ApplicationError,
        cast(Callable, application_exception_handler),
    )
    app.add_exception_handler(
        ValidationError,
        cast(Callable, validation_error_handler),
    )
    app.add_exception_handler(Exception, general_exception_handler)
