"""
Seed service for idempotent database population.

This module provides functions to seed the database with initial health data
in an idempotent manner, using stable keys to prevent duplicates.
"""

from typing import List

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.infrastructure.database.models.condition import Condition
from app.infrastructure.database.models.condition_symptom import ConditionSymptom
from app.infrastructure.database.models.emergency_rule import EmergencyRule
from app.infrastructure.database.models.recommendation import Recommendation
from app.infrastructure.database.models.symptom import Symptom
from app.infrastructure.database.seed_data import (
    SEED_CONDITIONS,
    SEED_CONDITION_SYMPTOMS,
    SEED_EMERGENCY_RULES,
    SEED_RECOMMENDATIONS,
    SEED_SYMPTOMS,
    ConditionData,
    ConditionSymptomData,
    EmergencyRuleData,
    RecommendationData,
    SymptomData,
)


def seed_symptoms(session: Session) -> dict[str, int]:
    """
    Seed symptoms table idempotently.

    Args:
        session: SQLAlchemy session

    Returns:
        Mapping of symptom keys to database IDs
    """
    key_to_id = {}

    for symptom_data in SEED_SYMPTOMS:
        # Check if symptom already exists by key (name in DB)
        stmt = select(Symptom).where(Symptom.name == symptom_data.key)
        existing = session.execute(stmt).scalar_one_or_none()

        if existing:
            # Update existing symptom
            existing.description = symptom_data.description
            existing.common_name = symptom_data.common_name
            key_to_id[symptom_data.key] = existing.id
        else:
            # Create new symptom
            new_symptom = Symptom(
                name=symptom_data.key,
                description=symptom_data.description,
                common_name=symptom_data.common_name,
            )
            session.add(new_symptom)
            session.flush()
            key_to_id[symptom_data.key] = new_symptom.id

    return key_to_id


def seed_conditions(session: Session) -> dict[str, int]:
    """
    Seed conditions table idempotently.

    Args:
        session: SQLAlchemy session

    Returns:
        Mapping of condition keys to database IDs
    """
    key_to_id = {}

    for condition_data in SEED_CONDITIONS:
        # Check if condition already exists by key (name in DB)
        stmt = select(Condition).where(Condition.name == condition_data.key)
        existing = session.execute(stmt).scalar_one_or_none()

        if existing:
            # Update existing condition
            existing.description = condition_data.description
            existing.severity = condition_data.severity
            existing.icd_code = condition_data.icd_code
            existing.common_name = condition_data.common_name
            key_to_id[condition_data.key] = existing.id
        else:
            # Create new condition
            new_condition = Condition(
                name=condition_data.key,
                description=condition_data.description,
                severity=condition_data.severity,
                icd_code=condition_data.icd_code,
                common_name=condition_data.common_name,
            )
            session.add(new_condition)
            session.flush()
            key_to_id[condition_data.key] = new_condition.id

    return key_to_id


def seed_condition_symptoms(
    session: Session,
    symptom_map: dict[str, int],
    condition_map: dict[str, int],
) -> None:
    """
    Seed condition_symptoms join table idempotently.

    Args:
        session: SQLAlchemy session
        symptom_map: Mapping of symptom keys to IDs
        condition_map: Mapping of condition keys to IDs
    """
    for cs_data in SEED_CONDITION_SYMPTOMS:
        symptom_id = symptom_map[cs_data.symptom_key]
        condition_id = condition_map[cs_data.condition_key]

        # Check if relationship already exists
        stmt = select(ConditionSymptom).where(
            ConditionSymptom.symptom_id == symptom_id,
            ConditionSymptom.condition_id == condition_id,
        )
        existing = session.execute(stmt).scalar_one_or_none()

        if existing:
            # Update weight and is_primary if changed
            existing.weight = cs_data.weight
            existing.is_primary = cs_data.is_primary
        else:
            # Create new relationship
            new_cs = ConditionSymptom(
                symptom_id=symptom_id,
                condition_id=condition_id,
                weight=cs_data.weight,
                is_primary=cs_data.is_primary,
            )
            session.add(new_cs)


def seed_emergency_rules(
    session: Session,
    condition_map: dict[str, int],
) -> None:
    """
    Seed emergency_rules table idempotently.

    Args:
        session: SQLAlchemy session
        condition_map: Mapping of condition keys to IDs
    """
    for rule_data in SEED_EMERGENCY_RULES:
        condition_id = condition_map[rule_data.condition_key]

        # Check if rule already exists by condition_id and rule_name
        stmt = select(EmergencyRule).where(
            EmergencyRule.condition_id == condition_id,
            EmergencyRule.rule_name == rule_data.rule_name,
        )
        existing = session.execute(stmt).scalar_one_or_none()

        if existing:
            # Update fields if changed
            existing.description = rule_data.description
            existing.urgency = rule_data.urgency
            existing.action_required = rule_data.action_required
        else:
            # Create new rule
            new_rule = EmergencyRule(
                condition_id=condition_id,
                rule_name=rule_data.rule_name,
                description=rule_data.description,
                urgency=rule_data.urgency,
                action_required=rule_data.action_required,
            )
            session.add(new_rule)


def seed_recommendations(
    session: Session,
    condition_map: dict[str, int],
) -> None:
    """
    Seed recommendations table idempotently.

    Args:
        session: SQLAlchemy session
        condition_map: Mapping of condition keys to IDs
    """
    for rec_data in SEED_RECOMMENDATIONS:
        condition_id = condition_map[rec_data.condition_key]

        # Check if recommendation already exists by condition_id, type, and title
        stmt = select(Recommendation).where(
            Recommendation.condition_id == condition_id,
            Recommendation.recommendation_type == rec_data.recommendation_type,
            Recommendation.title == rec_data.title,
        )
        existing = session.execute(stmt).scalar_one_or_none()

        if existing:
            # Update content and approval status if changed
            existing.content = rec_data.content
            existing.is_approved = rec_data.is_approved
        else:
            # Create new recommendation
            new_rec = Recommendation(
                condition_id=condition_id,
                recommendation_type=rec_data.recommendation_type,
                title=rec_data.title,
                content=rec_data.content,
                is_approved=rec_data.is_approved,
            )
            session.add(new_rec)


def seed_all(session: Session) -> None:
    """
    Seed all health data tables idempotently.

    This function orchestrates the seeding of all tables in the correct order
    to maintain referential integrity. It can be run multiple times without
    creating duplicates.

    Args:
        session: SQLAlchemy session

    Example:
        >>> from sqlalchemy.orm import Session
        >>> from app.infrastructure.database.session import engine
        >>> with Session(engine) as session:
        ...     seed_all(session)
        ...     session.commit()
    """
    # Seed in dependency order
    symptom_map = seed_symptoms(session)
    condition_map = seed_conditions(session)
    seed_condition_symptoms(session, symptom_map, condition_map)
    seed_emergency_rules(session, condition_map)
    seed_recommendations(session, condition_map)

    # Flush to ensure all IDs are assigned
    session.flush()
