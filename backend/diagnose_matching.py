"""Diagnostic script to check symptom matching."""

import asyncio

from app.infrastructure.database.session import get_db_session, init_database
from app.repositories.implementations.condition_repository import ConditionRepository
from app.repositories.implementations.symptom_repository import SymptomRepository


async def diagnose():
    """Check if symptoms are being matched correctly."""
    print("=" * 60)
    print("Symptom Matching Diagnostic")
    print("=" * 60)
    
    await init_database()
    
    async for session in get_db_session():
        symptom_repo = SymptomRepository(session)
        condition_repo = ConditionRepository(session)
        
        # Test 1: Check if symptoms exist in DB
        print("\n1. Testing symptom lookup:")
        test_symptoms = ["runny_nose", "sore_throat", "cough"]
        matched = await symptom_repo.find_by_names(test_symptoms)
        print(f"   Input: {test_symptoms}")
        print(f"   Matched: {len(matched)} symptoms")
        for s in matched:
            print(f"     - {s.name} (ID: {s.id})")
        
        if not matched:
            print("   ✗ NO SYMPTOMS MATCHED!")
            break
        
        # Test 2: Check condition matches and calculate confidence
        print("\n2. Testing condition matching and confidence:")
        symptom_ids = [s.id for s in matched]
        condition_matches = await condition_repo.find_by_symptom_ids(symptom_ids)
        print(f"   Found {len(condition_matches)} condition matches:")
        
        # Simulate _rank_conditions logic
        symptom_id_set = set(symptom_ids)
        ranked = []
        for condition, condition_symptoms in condition_matches:
            matched_cs = [cs for cs in condition_symptoms if cs.symptom_id in symptom_id_set]
            if not matched_cs:
                continue
            
            total_weight = sum(cs.weight for cs in matched_cs)
            primary_bonus = 0.2 if any(cs.is_primary for cs in matched_cs) else 0.0
            match_ratio = len(matched_cs) / len(condition_symptoms)
            
            confidence = min(
                1.0,
                (total_weight / len(matched_cs)) * 0.6 + match_ratio * 0.2 + primary_bonus,
            )
            
            print(f"\n     {condition.name}:")
            print(f"       Matched symptoms: {len(matched_cs)}/{len(condition_symptoms)}")
            print(f"       Total weight: {total_weight}")
            print(f"       Match ratio: {match_ratio:.2f}")
            print(f"       Primary bonus: {primary_bonus}")
            print(f"       Confidence: {confidence:.2f}")
            
            ranked.append((condition.name, confidence, condition.id))
        
        ranked.sort(key=lambda x: x[1], reverse=True)
        
        print("\n3. Ranked conditions:")
        for i, (name, conf, cond_id) in enumerate(ranked, 1):
            print(f"   {i}. {name}: {conf:.2f}")
        
        # Test 4: Check emergency rules for top 2 with confidence >= 0.4
        print("\n4. Testing emergency rules (top 2, conf >= 0.4):")
        top_conditions = [(name, conf, cond_id) for name, conf, cond_id in ranked[:2] if conf >= 0.4]
        print(f"   Candidates for emergency check: {[c[0] for c in top_conditions]}")
        
        from app.repositories.implementations.emergency_rule_repository import EmergencyRuleRepository
        emergency_repo = EmergencyRuleRepository(session)
        
        condition_ids = [cond_id for _, _, cond_id in top_conditions]
        emergency_rules = await emergency_repo.find_active_by_condition_ids(condition_ids)
        print(f"   Found {len(emergency_rules)} emergency rules")
        for rule in emergency_rules:
            print(f"     - {rule.rule_name} (Urgency: {rule.urgency.value})")
        
        break
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    asyncio.run(diagnose())
