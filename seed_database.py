"""
Seed script to populate the database with test calculation data.
Run this locally to insert test data for verification.

Usage:
    python seed_database.py
"""

import os
import sys
from sqlalchemy.orm import Session

# Add the app directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import get_engine
from app.models import Base, User, Calculation


def seed_database():
    """Populate the database with test data."""
    
    # Create all tables (if they don't exist)
    engine = get_engine()
    Base.metadata.create_all(engine)
    
    with Session(engine) as session:
        # Check if data already exists
        existing_calcs = session.query(Calculation).count()
        if existing_calcs > 0:
            print(f"⚠️  Database already has {existing_calcs} calculations. Skipping seed.")
            return
        
        # Create test users
        print("📝 Creating test users...")
        alice = User(
            username="alice",
            email="alice@example.com",
            password_hash="hashed_password_alice"
        )
        bob = User(
            username="bob",
            email="bob@example.com",
            password_hash="hashed_password_bob"
        )
        charlie = User(
            username="charlie",
            email="charlie@example.com",
            password_hash="hashed_password_charlie"
        )
        
        session.add_all([alice, bob, charlie])
        session.flush()  # Flush to get IDs without committing yet
        
        # Create test calculations
        print("📊 Creating test calculations...")
        calculations = [
            Calculation(a=10.0, b=5.0, type="Add", result=15.0, user_id=alice.id),
            Calculation(a=20.0, b=8.0, type="Sub", result=12.0, user_id=alice.id),
            Calculation(a=4.0, b=5.0, type="Multiply", result=20.0, user_id=bob.id),
            Calculation(a=100.0, b=4.0, type="Divide", result=25.0, user_id=bob.id),
            Calculation(a=7.5, b=2.5, type="Add", result=10.0, user_id=charlie.id),
            Calculation(a=50.0, b=10.0, type="Sub", result=40.0, user_id=charlie.id),
            Calculation(a=3.0, b=7.0, type="Multiply", result=21.0, user_id=None),  # No user
            Calculation(a=144.0, b=12.0, type="Divide", result=12.0, user_id=None),  # No user
        ]
        
        session.add_all(calculations)
        session.commit()
        
        print("✅ Database seeded successfully!")
        print(f"   - Created {session.query(User).count()} users")
        print(f"   - Created {session.query(Calculation).count()} calculations")


if __name__ == "__main__":
    try:
        seed_database()
    except Exception as e:
        print(f"❌ Error seeding database: {e}")
        sys.exit(1)
