import os
import sys
from pathlib import Path

# Add the backend directory to the path so we can import our modules
sys.path.insert(0, str(Path(__file__).parent))

from models.database import engine, Base


def init_database():
    """
    Initialize the database by creating all tables.
    """
    print("Initializing database...")

    try:
        # Create all tables defined in the models
        Base.metadata.create_all(bind=engine)
        print("Database initialized successfully!")
        print("All tables created:")
        for table in Base.metadata.tables:
            print(f"  - {table}")
        
        return True
    except Exception as e:
        print(f"Error initializing database: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Main function to run the database initialization script."""
    success = init_database()
    
    if success:
        print("\nDatabase initialization completed successfully!")
        return 0
    else:
        print("\nDatabase initialization failed!")
        return 1


if __name__ == "__main__":
    sys.exit(main())

