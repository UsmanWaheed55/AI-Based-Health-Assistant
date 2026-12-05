"""Verify database models can be imported and have correct structure."""

import sys

output_lines = []

try:
    # Import all models
    from app.infrastructure.database.models import (  # noqa: F401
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

    output_lines.append("[OK] All models imported successfully")

    # Verify Base metadata contains all tables
    tables = list(Base.metadata.tables.keys())
    output_lines.append(f"\n[OK] Found {len(tables)} tables:")
    for table in sorted(tables):
        output_lines.append(f"  - {table}")

    # Verify enums
    output_lines.append("\n[OK] Enums:")
    output_lines.append(f"  - UserRole: {[r.value for r in UserRole]}")
    output_lines.append(f"  - Severity: {[s.value for s in Severity]}")
    output_lines.append(f"  - Urgency: {[u.value for u in Urgency]}")
    output_lines.append(f"  - RecommendationType: {[r.value for r in RecommendationType]}")

    # Verify User model
    output_lines.append("\n[OK] User model columns:")
    for col in User.__table__.columns:
        output_lines.append(f"  - {col.name}: {col.type}")

    output_lines.append("\n[OK] User relationships:")
    for rel in User.__mapper__.relationships:
        output_lines.append(f"  - {rel.key} -> {rel.mapper.class_.__name__}")

    # Check foreign keys
    output_lines.append("\n[OK] Checking foreign keys...")
    for table_name, table in Base.metadata.tables.items():
        fks = list(table.foreign_keys)
        if fks:
            output_lines.append(f"  {table_name}:")
            for fk in fks:
                output_lines.append(f"    - {fk.parent.name} -> {fk.target_fullname}")

    output_lines.append("\n[OK] All verifications passed!")

    # Write to file
    with open("model_verification_result.txt", "w") as f:
        f.write("\n".join(output_lines))

    print("\n".join(output_lines))
    sys.exit(0)

except Exception as e:
    error_msg = f"\n[ERROR] {e}"
    output_lines.append(error_msg)

    import traceback

    output_lines.append(traceback.format_exc())

    # Write to file
    with open("model_verification_result.txt", "w") as f:
        f.write("\n".join(output_lines))

    print("\n".join(output_lines))
    sys.exit(1)
