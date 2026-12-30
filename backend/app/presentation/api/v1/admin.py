"""Admin dashboard API endpoints."""

import logging
from datetime import datetime, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.infrastructure.database.models.condition import Condition
from app.infrastructure.database.models.prediction import Prediction
from app.infrastructure.database.models.symptom_check import SymptomCheck
from app.infrastructure.database.models.user import User
from app.presentation.dependencies import get_database
from app.presentation.dependencies.auth import AdminUser
from app.presentation.schemas.admin import (
    AdminDashboardResponse,
    DashboardStatsSchema,
    RecentCheckSchema,
    UserStatsSchema,
)

router = APIRouter(prefix="/admin", tags=["admin"])
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/dashboard", response_model=AdminDashboardResponse)
async def get_admin_dashboard(
    admin: AdminUser,
    db: Annotated[AsyncSession, Depends(get_database)],
) -> AdminDashboardResponse:
    """
    Get complete admin dashboard data.
    
    Requires admin role.
    """
    try:
        # Get current time for time-based queries
        now = datetime.utcnow()
        last_24h = now - timedelta(hours=24)
        last_7d = now - timedelta(days=7)
        last_30d = now - timedelta(days=30)

        # --- Dashboard Stats ---
        
        # Total users
        total_users_result = await db.execute(select(func.count(User.id)))
        total_users = total_users_result.scalar_one()

        # Total checks
        total_checks_result = await db.execute(select(func.count(SymptomCheck.id)))
        total_checks = total_checks_result.scalar_one()

        # Total emergency alerts - count checks where session_data contains "emergency_detected": true
        # Since we don't store is_emergency in predictions, we need to parse session_data or count differently
        # For now, we'll estimate as 0 and can enhance later with proper storage
        total_emergency_alerts = 0

        # Checks in last 24 hours
        checks_24h_result = await db.execute(
            select(func.count(SymptomCheck.id)).where(SymptomCheck.created_at >= last_24h)
        )
        checks_last_24h = checks_24h_result.scalar_one()

        # New users in last 7 days
        new_users_7d_result = await db.execute(
            select(func.count(User.id)).where(User.created_at >= last_7d)
        )
        new_users_last_7d = new_users_7d_result.scalar_one()

        # Active users in last 30 days (users who made at least one check)
        active_users_30d_result = await db.execute(
            select(func.count(func.distinct(SymptomCheck.user_id))).where(
                SymptomCheck.created_at >= last_30d
            )
        )
        active_users_last_30d = active_users_30d_result.scalar_one()

        stats = DashboardStatsSchema(
            total_users=total_users,
            total_checks=total_checks,
            total_emergency_alerts=total_emergency_alerts,
            checks_last_24h=checks_last_24h,
            new_users_last_7d=new_users_last_7d,
            active_users_last_30d=active_users_last_30d,
        )

        # --- Recent Users ---
        
        # Get 20 most recent users with their check counts
        recent_users_query = (
            select(User, func.count(SymptomCheck.id).label("total_checks"))
            .outerjoin(SymptomCheck, User.id == SymptomCheck.user_id)
            .group_by(User.id)
            .order_by(User.created_at.desc())
            .limit(20)
        )
        recent_users_result = await db.execute(recent_users_query)
        recent_users_data = recent_users_result.all()

        recent_users = [
            UserStatsSchema(
                id=user.id,
                email=user.email,
                full_name=user.full_name,
                role=user.role.value,
                is_active=user.is_active,
                is_verified=user.is_verified,
                created_at=user.created_at,
                total_checks=check_count,
            )
            for user, check_count in recent_users_data
        ]

        # --- Recent Checks ---
        
        # Get 30 most recent symptom checks with predictions and conditions
        recent_checks_query = (
            select(SymptomCheck)
            .options(
                selectinload(SymptomCheck.user),
                selectinload(SymptomCheck.predictions).selectinload(Prediction.condition),
            )
            .order_by(SymptomCheck.created_at.desc())
            .limit(30)
        )
        recent_checks_result = await db.execute(recent_checks_query)
        recent_checks_data = recent_checks_result.scalars().all()

        recent_checks = []
        for check in recent_checks_data:
            # Get top prediction (highest confidence)
            top_condition_name = None
            top_confidence = None
            
            if check.predictions:
                # Sort by confidence and get top one
                sorted_predictions = sorted(
                    check.predictions,
                    key=lambda p: p.confidence_score if p.confidence_score else 0,
                    reverse=True,
                )
                if sorted_predictions:
                    top_pred = sorted_predictions[0]
                    top_confidence = top_pred.confidence_score
                    # Get condition name from relationship
                    if top_pred.condition:
                        top_condition_name = top_pred.condition.name

            # Check session_data for emergency status
            is_emergency = False
            if check.session_data:
                try:
                    import json
                    session = json.loads(check.session_data)
                    is_emergency = session.get("emergency_detected", False)
                except (json.JSONDecodeError, TypeError):
                    pass

            recent_checks.append(
                RecentCheckSchema(
                    id=check.id,
                    user_email=check.user.email,
                    user_name=check.user.full_name,
                    reported_symptoms=check.reported_symptoms,
                    top_condition=top_condition_name,
                    confidence_score=top_confidence,
                    is_emergency=is_emergency,
                    created_at=check.created_at,
                )
            )

        return AdminDashboardResponse(
            stats=stats,
            recent_users=recent_users,
            recent_checks=recent_checks,
        )
    
    except Exception as e:
        logger.error(f"Error fetching admin dashboard data: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch admin dashboard data: {str(e)}"
        )


@router.get("/users", response_model=list[UserStatsSchema])
async def get_all_users(
    admin: AdminUser,
    db: Annotated[AsyncSession, Depends(get_database)],
    skip: int = 0,
    limit: int = 100,
) -> list[UserStatsSchema]:
    """
    Get all registered users with their stats.
    
    Requires admin role.
    """
    try:
        # Get users with check counts
        users_query = (
            select(User, func.count(SymptomCheck.id).label("total_checks"))
            .outerjoin(SymptomCheck, User.id == SymptomCheck.user_id)
            .group_by(User.id)
            .order_by(User.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        users_result = await db.execute(users_query)
        users_data = users_result.all()

        return [
            UserStatsSchema(
                id=user.id,
                email=user.email,
                full_name=user.full_name,
                role=user.role.value,
                is_active=user.is_active,
                is_verified=user.is_verified,
                created_at=user.created_at,
                total_checks=check_count,
            )
            for user, check_count in users_data
        ]
    
    except Exception as e:
        logger.error(f"Error fetching users list: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch users list: {str(e)}"
        )
