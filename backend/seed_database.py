"""Script to seed the database with initial health data."""

import asyncio
import sys

from sqlalchemy import text

from app.infrastructure.database.seed_service import seed_all
from app.infrastructure.database.session import get_db_session, init_database


def _do_seed(sync_session):
    """Execute seeding in sync context.

    This is called by run_sync with the synchronous session.
    """
    seed_all(sync_session)


async def run_seed():
    """Initialize database and run seed data."""
    print("=" * 60)
    print("Database Seeding Script")
    print("=" * 60)

    # Initialize database connection
    print("\n1. Initializing database connection...")
    await init_database()
    print("   ✓ Database initialized")

    # Seed data using async session
    print("\n2. Seeding data...")

    try:
        # Get session from generator
        async for async_session in get_db_session():
            try:
                # Use run_sync to execute synchronous seeding code
                # run_sync passes the sync connection object to the callable
                await async_session.run_sync(lambda sync_conn: _do_seed(sync_conn))
                # Must commit the async session after run_sync
                await async_session.commit()
                print("   ✓ All data seeded successfully")
                break  # Exit after first (and only) session
            except Exception as e:
                await async_session.rollback()
                print(f"   ✗ Seeding failed: {e}")
                import traceback

                traceback.print_exc()
                raise
    except Exception as e:
        print(f"   ✗ Failed to get database session: {e}")
        sys.exit(1)

    # Verify seeded data
    print("\n3. Verifying seeded data...")
    async for session in get_db_session():
        try:
            # Count records
            symptoms_count = (await session.execute(text("SELECT COUNT(*) FROM symptoms"))).scalar()
            conditions_count = (
                await session.execute(text("SELECT COUNT(*) FROM conditions"))
            ).scalar()
            condition_symptoms_count = (
                await session.execute(text("SELECT COUNT(*) FROM condition_symptoms"))
            ).scalar()
            emergency_rules_count = (
                await session.execute(text("SELECT COUNT(*) FROM emergency_rules"))
            ).scalar()
            recommendations_count = (
                await session.execute(text("SELECT COUNT(*) FROM recommendations"))
            ).scalar()

            print(f"   Symptoms: {symptoms_count}")
            print(f"   Conditions: {conditions_count}")
            print(f"   Condition-Symptoms mappings: {condition_symptoms_count}")
            print(f"   Emergency rules: {emergency_rules_count}")
            print(f"   Recommendations: {recommendations_count}")
            break  # Exit after verification
        except Exception as e:
            print(f"   ✗ Verification failed: {e}")

    print("\n" + "=" * 60)
    print("Seeding Complete!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(run_seed())
