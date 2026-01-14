import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.database import init_db, engine
from app.models import User, Book, Quote

async def main():
    print("🚀 Initializing database...")
    
    try:
        await init_db()
        print("✓ Database initialized successfully!")
        print("✓ Tables created:")
        print("  - users")
        print("  - books")
        print("  - quotes")
    except Exception as e:
        print(f"✗ Error initializing database: {e}")
        return 1
    finally:
        await engine.dispose()
    
    return 0

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
