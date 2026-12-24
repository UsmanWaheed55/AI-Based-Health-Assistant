"""Manually test user registration logic outside FastAPI."""

import asyncio
from sqlalchemy import select
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from app.infrastructure.database.models.user import User
from app.infrastructure.security.password import hash_password


async def main():
    print("Creating async engine...")
    engine = create_async_engine("sqlite+aiosqlite:///./health_assistant.db", echo=True)
    
    print("Creating session maker...")
    AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    print("Creating session...")
    async with AsyncSessionLocal() as session:
        try:
            print("\n1. Hashing password...")
            password_hash = hash_password("TestPassword123!")
            print(f"   Hash: {password_hash[:30]}...")
            
            print("\n2. Creating User object...")
            test_email = f"manual{asyncio.get_event_loop().time()}@example.com"
            user = User(
                email=test_email,
                password_hash=password_hash,
                full_name="Manual Test User",
            )
            print(f"   User: {user}")
            print(f"   Email: {user.email}")
            print(f"   Role: {user.role}")
            
            print("\n3. Adding to session...")
            session.add(user)
            
            print("\n4. Committing...")
            await session.commit()
            
            print("\n5. Refreshing user...")
            await session.refresh(user)
            
            print(f"\n✓ SUCCESS!")
            print(f"   ID: {user.id}")
            print(f"   Email: {user.email}")
            print(f"   Full Name: {user.full_name}")
            print(f"   Role: {user.role}")
            print(f"   Is Active: {user.is_active}")
            print(f"   Is Verified: {user.is_verified}")
            
        except Exception as e:
            print(f"\n✗ ERROR: {type(e).__name__}: {str(e)}")
            import traceback
            traceback.print_exc()
    
    print("\nClosing engine...")
    await engine.dispose()
    print("Done!")


if __name__ == "__main__":
    asyncio.run(main())
