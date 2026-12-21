"""Test script to verify SQLite database setup and API endpoints."""

import asyncio
import json
from pathlib import Path

import httpx


async def test_database_and_endpoints():
    """Test database creation and API endpoints."""
    base_url = "http://localhost:8000"
    
    print("=" * 60)
    print("SQLite Database & API Test")
    print("=" * 60)
    
    # Check if database file exists
    db_path = Path("./local_dev.db")
    print(f"\n1. Checking database file: {db_path.absolute()}")
    if db_path.exists():
        print(f"   ✓ Database file exists ({db_path.stat().st_size} bytes)")
    else:
        print("   ✗ Database file does NOT exist")
    
    async with httpx.AsyncClient(timeout=10.0) as client:
        # Test 1: Health check
        print("\n2. Testing GET /api/v1/health/ready")
        try:
            response = await client.get(f"{base_url}/api/v1/health/ready")
            print(f"   Status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"   Response: {json.dumps(data, indent=2)}")
                db_status = data.get("dependencies", {}).get("database", {}).get("status")
                if db_status == "healthy":
                    print("   ✓ Database is healthy")
                else:
                    print(f"   ✗ Database status: {db_status}")
            else:
                print(f"   ✗ Unexpected status code: {response.status_code}")
                print(f"   Response: {response.text}")
        except Exception as e:
            print(f"   ✗ Error: {e}")
        
        # Test 2: Register a new user
        print("\n3. Testing POST /api/v1/auth/register")
        import random
        random_email = f"testuser{random.randint(1000, 9999)}@example.com"
        register_data = {
            "email": random_email,
            "password": "SecurePassword123!",
            "full_name": "Test User"
        }
        try:
            response = await client.post(
                f"{base_url}/api/v1/auth/register",
                json=register_data
            )
            print(f"   Status: {response.status_code}")
            if response.status_code == 201:
                data = response.json()
                print(f"   ✓ User registered successfully")
                print(f"   User ID: {data.get('id')}")
                print(f"   Email: {data.get('email')}")
                # Use this email for login
                register_data["email"] = random_email
            elif response.status_code == 400:
                print(f"   ⚠ User might already exist, using fallback")
                # Use default email for login
                register_data["email"] = "testuser@example.com"
            else:
                print(f"   ✗ Unexpected status code: {response.status_code}")
                print(f"   Response: {response.text}")
        except Exception as e:
            print(f"   ✗ Error: {e}")
        
        # Test 3: Login
        print("\n4. Testing POST /api/v1/auth/login")
        login_data = {
            "email": register_data["email"],  # Use email field, not username
            "password": "SecurePassword123!"
        }
        access_token = None
        try:
            # Send as JSON, not form data
            response = await client.post(
                f"{base_url}/api/v1/auth/login",
                json=login_data  # Use json instead of data
            )
            print(f"   Status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                access_token = data.get("access_token")
                print(f"   ✓ Login successful")
                print(f"   Access Token: {access_token[:50]}...")
                print(f"   Token Type: {data.get('token_type')}")
            else:
                print(f"   ✗ Unexpected status code: {response.status_code}")
                print(f"   Response: {response.text}")
        except Exception as e:
            print(f"   ✗ Error: {e}")
        
        # Test 4: Access protected endpoint
        if access_token:
            print("\n5. Testing authenticated request (GET /api/v1/users/me)")
            try:
                response = await client.get(
                    f"{base_url}/api/v1/users/me",
                    headers={"Authorization": f"Bearer {access_token}"}
                )
                print(f"   Status: {response.status_code}")
                if response.status_code == 200:
                    data = response.json()
                    print(f"   ✓ Authenticated request successful")
                    print(f"   User: {data.get('email')} (Role: {data.get('role')})")
                else:
                    print(f"   ✗ Unexpected status code: {response.status_code}")
            except Exception as e:
                print(f"   ✗ Error: {e}")
    
    print("\n" + "=" * 60)
    print("Test Complete")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(test_database_and_endpoints())
