"""Integration tests for symptom check endpoints."""

from uuid import uuid4

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.database.models.symptom import Symptom
from app.infrastructure.database.models.symptom_check import SymptomCheck
from app.infrastructure.database.models.user import User
from app.infrastructure.security.jwt import create_access_token
from app.infrastructure.security.password import hash_password


@pytest.fixture
async def test_user(db_session: AsyncSession) -> User:
    """Create a test user with unique email."""
    user = User(
        email=f"symptom_test_{uuid4().hex[:8]}@test.example.com",
        password_hash=hash_password("testpassword123"),
        full_name="Symptom Test User",
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest.fixture
def test_user_token(test_user: User) -> str:
    """Create a valid token for test user."""
    return create_access_token(data={"sub": str(test_user.id), "email": test_user.email})


@pytest.mark.asyncio
async def test_symptom_check_requires_authentication(client: AsyncClient):
    """Test that symptom check endpoint requires authentication."""
    response = await client.post(
        "/api/v1/symptom-checks",
        json={
            "symptoms": ["fever", "cough"],
        },
    )

    # Should return 403 Forbidden or 401 Unauthorized (depends on FastAPI security setup)
    assert response.status_code in [401, 403]


@pytest.mark.asyncio
async def test_symptom_check_validation_empty_symptoms(client: AsyncClient, test_user_token: str):
    """Test validation rejects empty symptom list."""
    response = await client.post(
        "/api/v1/symptom-checks",
        json={
            "symptoms": [],
        },
        headers={"Authorization": f"Bearer {test_user_token}"},
    )

    assert response.status_code == 422  # Validation error


@pytest.mark.asyncio
async def test_symptom_check_validation_blank_symptoms(client: AsyncClient, test_user_token: str):
    """Test validation rejects blank symptom strings."""
    response = await client.post(
        "/api/v1/symptom-checks",
        json={
            "symptoms": ["  ", ""],
        },
        headers={"Authorization": f"Bearer {test_user_token}"},
    )

    assert response.status_code == 422  # Validation error


@pytest.mark.asyncio
async def test_get_symptom_check_requires_authentication(client: AsyncClient):
    """Test that GET symptom check requires authentication."""
    check_id = uuid4()
    response = await client.get(f"/api/v1/symptom-checks/{check_id}")

    assert response.status_code in [401, 403]


# Note: Full integration tests with actual symptom matching and emergency detection
# require the database to be seeded with symptoms, conditions, and emergency rules.
# These tests would be added after seed data is loaded in the test database.


@pytest.mark.asyncio
async def test_symptom_check_creates_database_record(db_session: AsyncSession, test_user: User):
    """Test that symptom check creates a database record (service layer test)."""
    from app.application.services.symptom_analysis_service import SymptomAnalysisService
    from app.presentation.schemas.symptom_check import SymptomCheckRequest
    from app.repositories.implementations.condition_repository import ConditionRepository
    from app.repositories.implementations.emergency_rule_repository import (
        EmergencyRuleRepository,
    )
    from app.repositories.implementations.symptom_check_repository import (
        SymptomCheckRepository,
    )
    from app.repositories.implementations.symptom_repository import SymptomRepository

    service = SymptomAnalysisService(
        symptom_repo=SymptomRepository(db_session),
        condition_repo=ConditionRepository(db_session),
        emergency_rule_repo=EmergencyRuleRepository(db_session),
        symptom_check_repo=SymptomCheckRepository(db_session),
    )

    request = SymptomCheckRequest(
        symptoms=["test_symptom_1", "test_symptom_2"],
        severity="moderate",
    )

    result = await service.analyze_symptoms(
        user_id=test_user.id,
        request=request,
    )

    # Verify response structure
    assert result.id is not None
    assert result.user_id == test_user.id
    assert result.reported_symptoms == ["test_symptom_1", "test_symptom_2"]
    assert result.is_emergency is False
    assert result.medical_disclaimer is not None

    # Verify database record was created
    stmt = select(SymptomCheck).where(SymptomCheck.id == result.id)
    db_result = await db_session.execute(stmt)
    symptom_check = db_result.scalar_one_or_none()

    assert symptom_check is not None
    assert symptom_check.user_id == test_user.id
    assert symptom_check.reported_symptoms == ["test_symptom_1", "test_symptom_2"]


@pytest.mark.asyncio
async def test_emergency_rule_priority(db_session: AsyncSession, test_user: User):
    """Test that emergency rules are evaluated before condition matching."""
    from app.application.services.symptom_analysis_service import SymptomAnalysisService
    from app.infrastructure.database.models.condition import Condition
    from app.infrastructure.database.models.condition_symptom import ConditionSymptom
    from app.infrastructure.database.models.emergency_rule import EmergencyRule
    from app.infrastructure.database.models.enums import Severity, Urgency
    from app.presentation.schemas.symptom_check import SymptomCheckRequest
    from app.repositories.implementations.condition_repository import ConditionRepository
    from app.repositories.implementations.emergency_rule_repository import (
        EmergencyRuleRepository,
    )
    from app.repositories.implementations.symptom_check_repository import (
        SymptomCheckRepository,
    )
    from app.repositories.implementations.symptom_repository import SymptomRepository

    # Create test symptom
    test_symptom = Symptom(
        name="severe_chest_pain",
        description="Severe chest pain",
        common_name="Severe chest pain",
    )
    db_session.add(test_symptom)
    await db_session.commit()
    await db_session.refresh(test_symptom)

    # Create test condition
    test_condition = Condition(
        name="heart_attack_risk",
        description="Potential heart attack",
        severity=Severity.CRITICAL,
    )
    db_session.add(test_condition)
    await db_session.commit()
    await db_session.refresh(test_condition)

    # Create condition-symptom mapping
    cs = ConditionSymptom(
        condition_id=test_condition.id,
        symptom_id=test_symptom.id,
        weight=1.0,
        is_primary=True,
    )
    db_session.add(cs)

    # Create emergency rule
    emergency_rule = EmergencyRule(
        condition_id=test_condition.id,
        rule_name="Severe Chest Pain Emergency",
        description="Severe chest pain requires immediate attention",
        urgency=Urgency.EMERGENCY,
        action_required="Call 1122 immediately",
        is_active=True,
    )
    db_session.add(emergency_rule)
    await db_session.commit()

    # Test the service
    service = SymptomAnalysisService(
        symptom_repo=SymptomRepository(db_session),
        condition_repo=ConditionRepository(db_session),
        emergency_rule_repo=EmergencyRuleRepository(db_session),
        symptom_check_repo=SymptomCheckRepository(db_session),
    )

    request = SymptomCheckRequest(
        symptoms=["severe chest pain"],
        severity="severe",
    )

    result = await service.analyze_symptoms(
        user_id=test_user.id,
        request=request,
    )

    # Verify emergency was detected
    assert result.is_emergency is True
    assert result.emergency_alert is not None
    assert result.emergency_alert.urgency == "emergency"
    assert "1122" in result.emergency_alert.action_required.lower()
    # No regular conditions should be shown during emergency
    assert len(result.possible_conditions) == 0


@pytest.mark.asyncio
async def test_cross_user_access_blocked(db_session: AsyncSession):
    """Test that users cannot access other users' symptom checks."""
    # Create two users
    user1 = User(
        email="user1@test.example.com",
        password_hash=hash_password("password123"),
        full_name="User One",
    )
    user2 = User(
        email="user2@test.example.com",
        password_hash=hash_password("password123"),
        full_name="User Two",
    )
    db_session.add_all([user1, user2])
    await db_session.commit()
    await db_session.refresh(user1)
    await db_session.refresh(user2)

    # Create symptom check for user1
    symptom_check = SymptomCheck(
        user_id=user1.id,
        reported_symptoms=["fever"],
    )
    db_session.add(symptom_check)
    await db_session.commit()
    await db_session.refresh(symptom_check)

    # Try to access with user2's service
    from app.application.services.symptom_analysis_service import SymptomAnalysisService
    from app.repositories.implementations.condition_repository import ConditionRepository
    from app.repositories.implementations.emergency_rule_repository import (
        EmergencyRuleRepository,
    )
    from app.repositories.implementations.symptom_check_repository import (
        SymptomCheckRepository,
    )
    from app.repositories.implementations.symptom_repository import SymptomRepository

    service = SymptomAnalysisService(
        symptom_repo=SymptomRepository(db_session),
        condition_repo=ConditionRepository(db_session),
        emergency_rule_repo=EmergencyRuleRepository(db_session),
        symptom_check_repo=SymptomCheckRepository(db_session),
    )

    # User2 should not be able to access user1's check
    result = await service.get_symptom_check_by_id(
        check_id=symptom_check.id,
        user_id=user2.id,
        is_admin=False,
    )

    assert result is None  # Access denied
