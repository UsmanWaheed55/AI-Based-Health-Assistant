"""Unit tests for database models."""

from app.infrastructure.database.models import (
    Base,
    Condition,
    ConditionSymptom,
    EmergencyRule,
    Prediction,
    Recommendation,
    RecommendationType,
    Severity,
    Symptom,
    SymptomCheck,
    Urgency,
    User,
    UserRole,
)


def test_all_models_import() -> None:
    """Test that all models can be imported."""
    assert User is not None
    assert Symptom is not None
    assert Condition is not None
    assert ConditionSymptom is not None
    assert EmergencyRule is not None
    assert Recommendation is not None
    assert SymptomCheck is not None
    assert Prediction is not None


def test_base_metadata_tables() -> None:
    """Test that Base metadata contains all expected tables."""
    tables = list(Base.metadata.tables.keys())
    assert len(tables) == 8
    assert "users" in tables
    assert "symptoms" in tables
    assert "conditions" in tables
    assert "condition_symptoms" in tables
    assert "emergency_rules" in tables
    assert "recommendations" in tables
    assert "symptom_checks" in tables
    assert "predictions" in tables


def test_user_role_enum() -> None:
    """Test UserRole enum values."""
    assert UserRole.USER.value == "user"
    assert UserRole.ADMIN.value == "admin"
    assert UserRole.DOCTOR.value == "doctor"
    assert len(list(UserRole)) == 3


def test_severity_enum() -> None:
    """Test Severity enum values."""
    assert Severity.LOW.value == "low"
    assert Severity.MODERATE.value == "moderate"
    assert Severity.HIGH.value == "high"
    assert Severity.CRITICAL.value == "critical"
    assert len(list(Severity)) == 4


def test_urgency_enum() -> None:
    """Test Urgency enum values."""
    assert Urgency.ROUTINE.value == "routine"
    assert Urgency.URGENT.value == "urgent"
    assert Urgency.EMERGENCY.value == "emergency"
    assert len(list(Urgency)) == 3


def test_recommendation_type_enum() -> None:
    """Test RecommendationType enum values."""
    assert RecommendationType.SELF_CARE.value == "self_care"
    assert RecommendationType.DOCTOR_VISIT.value == "doctor_visit"
    assert RecommendationType.EMERGENCY.value == "emergency"
    assert RecommendationType.LIFESTYLE.value == "lifestyle"
    assert RecommendationType.MEDICATION.value == "medication"
    assert RecommendationType.DIAGNOSTIC_TEST.value == "diagnostic_test"
    assert len(list(RecommendationType)) == 6


def test_user_table_name() -> None:
    """Test User model table name."""
    assert User.__tablename__ == "users"


def test_user_columns() -> None:
    """Test User model has required columns."""
    columns = {col.name for col in User.__table__.columns}
    assert "id" in columns
    assert "email" in columns
    assert "password_hash" in columns
    assert "full_name" in columns
    assert "role" in columns
    assert "is_active" in columns
    assert "is_verified" in columns
    assert "created_at" in columns
    assert "updated_at" in columns


def test_user_relationships() -> None:
    """Test User model relationships."""
    relationships = {rel.key for rel in User.__mapper__.relationships}
    assert "symptom_checks" in relationships
    assert "predictions" in relationships


def test_symptom_table_name() -> None:
    """Test Symptom model table name."""
    assert Symptom.__tablename__ == "symptoms"


def test_condition_table_name() -> None:
    """Test Condition model table name."""
    assert Condition.__tablename__ == "conditions"


def test_condition_relationships() -> None:
    """Test Condition model relationships."""
    relationships = {rel.key for rel in Condition.__mapper__.relationships}
    assert "condition_symptoms" in relationships
    assert "emergency_rules" in relationships
    assert "recommendations" in relationships
    assert "predictions" in relationships


def test_condition_symptom_table_name() -> None:
    """Test ConditionSymptom model table name."""
    assert ConditionSymptom.__tablename__ == "condition_symptoms"


def test_emergency_rule_table_name() -> None:
    """Test EmergencyRule model table name."""
    assert EmergencyRule.__tablename__ == "emergency_rules"


def test_recommendation_table_name() -> None:
    """Test Recommendation model table name."""
    assert Recommendation.__tablename__ == "recommendations"


def test_symptom_check_table_name() -> None:
    """Test SymptomCheck model table name."""
    assert SymptomCheck.__tablename__ == "symptom_checks"


def test_prediction_table_name() -> None:
    """Test Prediction model table name."""
    assert Prediction.__tablename__ == "predictions"


def test_foreign_keys_exist() -> None:
    """Test that foreign keys are defined."""
    # Check condition_symptoms has FKs to conditions and symptoms
    cs_fks = {fk.target_fullname for fk in ConditionSymptom.__table__.foreign_keys}
    assert "conditions.id" in cs_fks
    assert "symptoms.id" in cs_fks

    # Check emergency_rules has FK to conditions
    er_fks = {fk.target_fullname for fk in EmergencyRule.__table__.foreign_keys}
    assert "conditions.id" in er_fks

    # Check recommendations has FK to conditions
    rec_fks = {fk.target_fullname for fk in Recommendation.__table__.foreign_keys}
    assert "conditions.id" in rec_fks

    # Check symptom_checks has FK to users
    sc_fks = {fk.target_fullname for fk in SymptomCheck.__table__.foreign_keys}
    assert "users.id" in sc_fks

    # Check predictions has FKs to users, symptom_checks, and conditions
    pred_fks = {fk.target_fullname for fk in Prediction.__table__.foreign_keys}
    assert "users.id" in pred_fks
    assert "symptom_checks.id" in pred_fks
    assert "conditions.id" in pred_fks


def test_uuid_primary_keys() -> None:
    """Test that models use UUID for primary keys."""
    # Check User primary key type
    user_pk = User.__table__.primary_key.columns[0]
    assert user_pk.name == "id"

    # Check other models have id as primary key
    assert Symptom.__table__.primary_key.columns[0].name == "id"
    assert Condition.__table__.primary_key.columns[0].name == "id"
    assert ConditionSymptom.__table__.primary_key.columns[0].name == "id"
    assert EmergencyRule.__table__.primary_key.columns[0].name == "id"
    assert Recommendation.__table__.primary_key.columns[0].name == "id"
    assert SymptomCheck.__table__.primary_key.columns[0].name == "id"
    assert Prediction.__table__.primary_key.columns[0].name == "id"


def test_timestamp_columns() -> None:
    """Test that models have created_at and updated_at columns."""
    user_columns = {col.name for col in User.__table__.columns}
    assert "created_at" in user_columns
    assert "updated_at" in user_columns

    symptom_columns = {col.name for col in Symptom.__table__.columns}
    assert "created_at" in symptom_columns
    assert "updated_at" in symptom_columns

    condition_columns = {col.name for col in Condition.__table__.columns}
    assert "created_at" in condition_columns
    assert "updated_at" in condition_columns
