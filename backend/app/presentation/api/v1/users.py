"""User endpoints."""

from fastapi import APIRouter, status

from app.presentation.dependencies.auth import CurrentUser
from app.presentation.schemas.auth import UserResponse

router = APIRouter(prefix="/users", tags=["users"])


@router.get(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    summary="Get current user",
    description="Get the currently authenticated user's information",
)
async def get_me(
    current_user: CurrentUser,
) -> CurrentUser:
    """Get current user information.

    Args:
        current_user: Current authenticated user

    Returns:
        Current user
    """
    return current_user
