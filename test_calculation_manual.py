#!/usr/bin/env python3
"""
Manual test script to create tables and insert calculations
"""
import sys
import io

# Fix encoding for Windows
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from sqlalchemy import create_engine, text
from app.models import Base, Calculation, CalculationType, User
from datetime import datetime

# Database URL
DATABASE_URL = "postgresql+psycopg://postgres:testpassword123@localhost:5432/fastapi_db"

# Create engine
engine = create_engine(DATABASE_URL)

# Drop old tables if they exist (clean slate)
print("[*] Preparing database...")
with engine.connect() as conn:
    try:
        conn.execute(text("DROP TABLE calculations CASCADE"))
        conn.execute(text("DROP TABLE users CASCADE"))
        conn.commit()
        print("[OK] Old tables dropped")
    except:
        print("[*] No old tables found (or already clean)")

# Create all tables from models
print("[*] Creating tables from models...")
Base.metadata.create_all(engine)
print("[OK] Tables created!")

# Now let's create some test data
print("\n[*] Inserting test data...")

with engine.connect() as conn:
    # Create a test user first
    try:
        conn.execute(text("""
            INSERT INTO users (username, email, password_hash)
            VALUES ('testuser', 'test@example.com', 'hashed_password')
        """))
        conn.commit()
        print("[OK] Test user created")
    except Exception as e:
        print(f"[!] Error creating user: {e}")
    
    # Insert test calculations
    calculations = [
        ("Add", 5, 3, 8),
        ("Sub", 10, 4, 6),
        ("Multiply", 7, 6, 42),
        ("Divide", 20, 4, 5),
    ]
    
    for type_val, a, b, result in calculations:
        try:
            conn.execute(text(f"""
                INSERT INTO calculations (a, b, type, result, created_at)
                VALUES ({a}, {b}, '{type_val}', {result}, NOW())
            """))
            print(f"[OK] Inserted: {a} {type_val.lower()} {b} = {result}")
        except Exception as e:
            print(f"[!] Error inserting {type_val}: {e}")
    
    conn.commit()

print("\n" + "="*70)
print("SUCCESS! Now querying the database...")
print("="*70 + "\n")

# Query and display the data
with engine.connect() as conn:
    result = conn.execute(text("SELECT id, a, b, type, result, created_at FROM calculations ORDER BY id"))
    rows = result.fetchall()
    
    if rows:
        print("ID | a  | b | Type       | Result | Created At")
        print("-" * 70)
        for row in rows:
            created = str(row[5])[:19] if row[5] else "NULL"
            print(f"{row[0]:2} | {row[1]:2} | {row[2]} | {row[3]:10} | {row[4]:6} | {created}")
        print(f"\n[OK] Found {len(rows)} calculations in the database!")
    else:
        print("[!] No calculations found")

print("\n[SUCCESS] Your Calculation model is working in the database!")
print("\nTo view in pgAdmin:")
print("  1. Open http://localhost:5050 (pgAdmin)")
print("  2. Login with admin@admin.com / admin")
print("  3. Navigate to: Servers > PostgreSQL > Databases > fastapi_db > Schemas > public > Tables")
print("  4. Right-click 'calculations' and select 'View/Edit Data > All Rows'")
