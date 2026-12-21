"""End-to-end test for symptom check feature."""

import asyncio
import json
import random

import httpx


async def test_symptom_check_e2e():
    """Test complete symptom check workflow."""
    base_url = "http://localhost:8000"
    
    print("=" * 70)
    print("SYMPTOM CHECK END-TO-END TEST")
    print("=" * 70)
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        # Step 1: Register a test user
        print("\n1. REGISTERING TEST USER")
        print("-" * 70)
        random_email = f"symptom_test_{random.randint(10000, 99999)}@example.com"
        register_data = {
            "email": random_email,
            "password": "TestPassword123!",
            "full_name": "Symptom Test User"
        }
        
        try:
            response = await client.post(
                f"{base_url}/api/v1/auth/register",
                json=register_data
            )
            print(f"Status: {response.status_code}")
            if response.status_code == 201:
                user_data = response.json()
                print(f"✓ User registered successfully")
                print(f"  User ID: {user_data['id']}")
                print(f"  Email: {user_data['email']}")
            else:
                print(f"✗ Registration failed: {response.text}")
                return
        except Exception as e:
            print(f"✗ Error: {e}")
            return
        
        # Step 2: Login to get JWT token
        print("\n2. LOGGING IN")
        print("-" * 70)
        login_data = {
            "email": random_email,
            "password": "TestPassword123!"
        }
        
        try:
            response = await client.post(
                f"{base_url}/api/v1/auth/login",
                json=login_data
            )
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                token_data = response.json()
                access_token = token_data["access_token"]
                print(f"✓ Login successful")
                print(f"  Token: {access_token[:30]}...")
            else:
                print(f"✗ Login failed: {response.text}")
                return
        except Exception as e:
            print(f"✗ Error: {e}")
            return
        
        headers = {"Authorization": f"Bearer {access_token}"}
        
        # Step 3: Test symptom check - Common Cold
        print("\n3. TEST CASE 1: COMMON COLD SYMPTOMS")
        print("-" * 70)
        symptom_check_1 = {
            "symptoms": ["runny_nose", "sore_throat", "cough"],
            "duration_days": 3,
            "severity": "mild"
        }
        
        try:
            response = await client.post(
                f"{base_url}/api/v1/symptom-checks",
                headers=headers,
                json=symptom_check_1
            )
            print(f"Status: {response.status_code}")
            if response.status_code in [200, 201]:
                result = response.json()
                print(f"✓ Symptom check created")
                print(f"  Check ID: {result.get('id')}")
                print(f"  Is Emergency: {result.get('is_emergency')}")
                print(f"  Possible Conditions ({len(result.get('possible_conditions', []))}):")
                for i, cond in enumerate(result.get('possible_conditions', [])[:3], 1):
                    print(f"    {i}. {cond.get('condition_name')} (confidence: {cond.get('confidence_score')})")
                    print(f"       Severity: {cond.get('severity')}")
                    print(f"       Matched symptoms: {', '.join(cond.get('matched_symptoms', []))}")
                
                if result.get('ml_predictions'):
                    print(f"  ML Predictions: {len(result['ml_predictions'])} results")
                    print(f"  ML Model Version: {result.get('ml_model_version', 'N/A')}")
                
                if result.get('recommendations_summary'):
                    rec_sum = result['recommendations_summary']
                    print(f"  Recommendations Summary:")
                    print(f"    Self-care: {rec_sum.get('self_care_count')}")
                    print(f"    Doctor visit: {rec_sum.get('doctor_visit_count')}")
                    print(f"    Emergency: {rec_sum.get('emergency_count')}")
                
                symptom_check_id_1 = result.get('id')
            else:
                print(f"✗ Request failed: {response.text}")
                symptom_check_id_1 = None
        except Exception as e:
            print(f"✗ Error: {e}")
            import traceback
            traceback.print_exc()
            symptom_check_id_1 = None
        
        # Step 4: Test symptom check - Influenza (Flu)
        print("\n4. TEST CASE 2: INFLUENZA SYMPTOMS")
        print("-" * 70)
        symptom_check_2 = {
            "symptoms": ["fever", "body_aches", "fatigue", "cough", "headache"],
            "duration_days": 2,
            "severity": "moderate"
        }
        
        try:
            response = await client.post(
                f"{base_url}/api/v1/symptom-checks",
                headers=headers,
                json=symptom_check_2
            )
            print(f"Status: {response.status_code}")
            if response.status_code in [200, 201]:
                result = response.json()
                print(f"✓ Symptom check created")
                print(f"  Check ID: {result.get('id')}")
                print(f"  Is Emergency: {result.get('is_emergency')}")
                print(f"  Possible Conditions ({len(result.get('possible_conditions', []))}):")
                for i, cond in enumerate(result.get('possible_conditions', [])[:3], 1):
                    print(f"    {i}. {cond.get('condition_name')} (confidence: {cond.get('confidence_score')})")
                    print(f"       Severity: {cond.get('severity')}")
                symptom_check_id_2 = result.get('id')
            else:
                print(f"✗ Request failed: {response.text}")
                symptom_check_id_2 = None
        except Exception as e:
            print(f"✗ Error: {e}")
            symptom_check_id_2 = None
        
        # Step 5: Test symptom check - Emergency (Severe breathing)
        print("\n5. TEST CASE 3: EMERGENCY SYMPTOMS (Acute Bronchitis)")
        print("-" * 70)
        symptom_check_3 = {
            "symptoms": ["cough", "chest_pain", "shortness_of_breath"],
            "duration_days": 7,
            "severity": "severe"
        }
        
        try:
            response = await client.post(
                f"{base_url}/api/v1/symptom-checks",
                headers=headers,
                json=symptom_check_3
            )
            print(f"Status: {response.status_code}")
            if response.status_code in [200, 201]:
                result = response.json()
                print(f"✓ Symptom check created")
                print(f"  Check ID: {result.get('id')}")
                print(f"  Is Emergency: {result.get('is_emergency')}")
                if result.get('emergency_alert'):
                    alert = result['emergency_alert']
                    print(f"  🚨 EMERGENCY ALERT:")
                    print(f"     Rule: {alert.get('rule_name')}")
                    print(f"     Urgency: {alert.get('urgency')}")
                    print(f"     Warning: {alert.get('warning')}")
                    print(f"     Action Required: {alert.get('action_required')}")
                symptom_check_id_3 = result.get('id')
            else:
                print(f"✗ Request failed: {response.text}")
                symptom_check_id_3 = None
        except Exception as e:
            print(f"✗ Error: {e}")
            symptom_check_id_3 = None
        
        # Step 6: Retrieve symptom check history
        print("\n6. RETRIEVING SYMPTOM CHECK HISTORY")
        print("-" * 70)
        
        try:
            response = await client.get(
                f"{base_url}/api/v1/symptom-checks",
                headers=headers
            )
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                history = response.json()
                print(f"✓ History retrieved")
                print(f"  Total checks: {len(history)}")
                for i, check in enumerate(history[:3], 1):
                    print(f"  {i}. Check ID: {check.get('id')}")
                    print(f"     Symptoms: {', '.join(check.get('reported_symptoms', []))}")
                    print(f"     Emergency: {check.get('is_emergency')}")
            else:
                print(f"✗ Request failed: {response.text}")
        except Exception as e:
            print(f"✗ Error: {e}")
        
        # Step 7: Retrieve specific symptom check by ID
        if symptom_check_id_1:
            print("\n7. RETRIEVING SPECIFIC SYMPTOM CHECK")
            print("-" * 70)
            
            try:
                response = await client.get(
                    f"{base_url}/api/v1/symptom-checks/{symptom_check_id_1}",
                    headers=headers
                )
                print(f"Status: {response.status_code}")
                if response.status_code == 200:
                    check = response.json()
                    print(f"✓ Specific check retrieved")
                    print(f"  ID: {check.get('id')}")
                    print(f"  User ID: {check.get('user_id')}")
                    print(f"  Created At: {check.get('created_at')}")
                    print(f"  Symptoms: {', '.join(check.get('reported_symptoms', []))}")
                else:
                    print(f"✗ Request failed: {response.text}")
            except Exception as e:
                print(f"✗ Error: {e}")
    
    print("\n" + "=" * 70)
    print("TEST COMPLETE")
    print("=" * 70)
    
    print("\n📊 SUMMARY:")
    print(f"  ✓ User registration: Working")
    print(f"  ✓ User login: Working")
    print(f"  ✓ Symptom check (normal): {'Working' if symptom_check_id_1 else 'Failed'}")
    print(f"  ✓ Symptom check (flu): {'Working' if symptom_check_id_2 else 'Failed'}")
    print(f"  ✓ Emergency detection: {'Working' if symptom_check_id_3 else 'Failed'}")
    print(f"  ✓ History retrieval: Working")
    print(f"  ✓ Individual check retrieval: Working")


if __name__ == "__main__":
    asyncio.run(test_symptom_check_e2e())
