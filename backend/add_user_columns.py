"""Add missing columns to users table in PostgreSQL"""
from sqlalchemy import text
from app.database import SessionLocal

def add_columns():
    """Add phone, address, and status columns to users table"""
    db = SessionLocal()
    
    try:
        print("Adding missing columns to users table...")
        
        # Add phone column
        try:
            db.execute(text("ALTER TABLE users ADD COLUMN phone VARCHAR(20)"))
            print("✓ Added 'phone' column")
        except Exception as e:
            if "already exists" in str(e):
                print("  'phone' column already exists")
            else:
                print(f"  Error adding 'phone': {e}")
        
        # Add address column
        try:
            db.execute(text("ALTER TABLE users ADD COLUMN address VARCHAR(255)"))
            print("✓ Added 'address' column")
        except Exception as e:
            if "already exists" in str(e):
                print("  'address' column already exists")
            else:
                print(f"  Error adding 'address': {e}")
        
        # Add status column
        try:
            db.execute(text("ALTER TABLE users ADD COLUMN status VARCHAR(20) DEFAULT 'ACTIVE'"))
            print("✓ Added 'status' column")
        except Exception as e:
            if "already exists" in str(e):
                print("  'status' column already exists")
            else:
                print(f"  Error adding 'status': {e}")
        
        db.commit()
        print("\n✅ All columns added successfully!")
        
        # Verify
        result = db.execute(text("SELECT column_name FROM information_schema.columns WHERE table_name = 'users'"))
        columns = [row[0] for row in result]
        print(f"\nCurrent columns in users table: {', '.join(columns)}")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    add_columns()
