"""Test imports of seed data files."""

try:
    from app.infrastructure.database.seed_data import (
        SEED_SYMPTOMS,
        SEED_CONDITIONS,
        SEED_CONDITION_SYMPTOMS,
        SEED_EMERGENCY_RULES,
        SEED_RECOMMENDATIONS,
    )
    print(f"[OK] Imported {len(SEED_SYMPTOMS)} symptoms")
    print(f"[OK] Imported {len(SEED_CONDITIONS)} conditions")
    print(f"[OK] Imported {len(SEED_CONDITION_SYMPTOMS)} condition-symptom mappings")
    print(f"[OK] Imported {len(SEED_EMERGENCY_RULES)} emergency rules")
    print(f"[OK] Imported {len(SEED_RECOMMENDATIONS)} recommendations")
    print("SUCCESS: All imports succeeded")
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()
