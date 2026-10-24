#!/usr/bin/env python
"""Verify backend setup is correct."""

import sys
from pathlib import Path

def check_imports():
    """Check if all imports work."""
    try:
        print("Checking imports...")
        
        # Add backend to path
        sys.path.insert(0, str(Path(__file__).parent / "backend"))
        
        # Try importing main app
        from app.main import app
        print("✓ app.main imports successfully")
        
        # Try importing settings
        from app.infrastructure.config.settings import get_settings
        settings = get_settings()
        print("✓ Settings load successfully")
        
        # Try importing error handlers
        from app.shared.errors.handlers import register_exception_handlers
        print("✓ Error handlers import successfully")
        
        # Try importing database
        from app.infrastructure.database.session import check_database_health
        print("✓ Database foundation imports successfully")
        
        # Try importing Redis
        from app.infrastructure.cache.redis import check_redis_health
        print("✓ Redis foundation imports successfully")
        
        print("\n✅ All imports successful!")
        return True
        
    except Exception as e:
        print(f"\n❌ Import failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def check_files():
    """Check if key files exist."""
    print("\nChecking file structure...")
    
    required_files = [
        "backend/pyproject.toml",
        "backend/README.md",
        "backend/app/main.py",
        "backend/app/presentation/api/v1/health.py",
        "backend/app/infrastructure/config/settings.py",
        "backend/app/infrastructure/database/session.py",
        "backend/app/infrastructure/cache/redis.py",
        "backend/app/infrastructure/logging/setup.py",
        "backend/app/shared/errors/exceptions.py",
        "backend/app/shared/errors/handlers.py",
        "backend/tests/conftest.py",
        ".github/workflows/ci.yml",
        ".pre-commit-config.yaml",
        ".env.example",
        "docs/architecture.md",
    ]
    
    root = Path(__file__).parent
    all_exist = True
    
    for file_path in required_files:
        full_path = root / file_path
        if full_path.exists():
            print(f"✓ {file_path}")
        else:
            print(f"✗ {file_path} - MISSING")
            all_exist = False
    
    if all_exist:
        print("\n✅ All required files exist!")
    else:
        print("\n❌ Some files are missing!")
    
    return all_exist


if __name__ == "__main__":
    files_ok = check_files()
    imports_ok = check_imports()
    
    if files_ok and imports_ok:
        print("\n" + "="*50)
        print("✅ SETUP VERIFICATION PASSED")
        print("="*50)
        sys.exit(0)
    else:
        print("\n" + "="*50)
        print("❌ SETUP VERIFICATION FAILED")
        print("="*50)
        sys.exit(1)
