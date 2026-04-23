"""Migration: add date_of_birth column to users table and populate sample DOB"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))

from sqlalchemy import text
from app.database import engine, SessionLocal

def migrate():
    db = SessionLocal()
    try:
        print("Checking for date_of_birth column...")
        result = db.execute(text("""
            SELECT column_name FROM information_schema.columns
            WHERE table_name='users' AND column_name='date_of_birth'
        """))
        exists = result.fetchone()

        if not exists:
            print("Adding date_of_birth column...")
            db.execute(text("ALTER TABLE users ADD COLUMN date_of_birth DATE"))
            db.commit()
            print("✓ date_of_birth column added")
        else:
            print("✓ date_of_birth column already exists")

        # Populate DOB for any users that don't have one yet
        print("Populating missing DOBs with a default value...")
        db.execute(text("""
            UPDATE users
            SET date_of_birth = '1990-01-05'
            WHERE date_of_birth IS NULL
        """))
        db.commit()
        print("✓ DOBs populated for users with no date_of_birth")

        # Show current state
        rows = db.execute(text("SELECT customer_id, name, date_of_birth FROM users")).fetchall()
        print("\nCurrent users:")
        for r in rows:
            print(f"  {r[0]} | {r[1]} | DOB: {r[2]}")

        print("\nMigration complete!")
    except Exception as e:
        db.rollback()
        print(f"Error: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    migrate()
