"""Add address fields to users table"""
from sqlalchemy import text
from app.database import SessionLocal

def add_address_fields():
    """Add address fields to users table"""
    db = SessionLocal()
    
    try:
        print("Adding address fields to users table...")
        
        # Add phone field
        try:
            db.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS phone VARCHAR(20)"))
            print("   ✓ Added phone column")
        except Exception as e:
            print(f"   - Phone column: {e}")
        
        # Add door_number field
        try:
            db.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS door_number VARCHAR(50)"))
            print("   ✓ Added door_number column")
        except Exception as e:
            print(f"   - Door number column: {e}")
        
        # Add street_address field
        try:
            db.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS street_address VARCHAR(200)"))
            print("   ✓ Added street_address column")
        except Exception as e:
            print(f"   - Street address column: {e}")
        
        # Add landmark field
        try:
            db.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS landmark VARCHAR(100)"))
            print("   ✓ Added landmark column")
        except Exception as e:
            print(f"   - Landmark column: {e}")
        
        # Add area field
        try:
            db.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS area VARCHAR(100)"))
            print("   ✓ Added area column")
        except Exception as e:
            print(f"   - Area column: {e}")
        
        # Add city field
        try:
            db.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS city VARCHAR(100)"))
            print("   ✓ Added city column")
        except Exception as e:
            print(f"   - City column: {e}")
        
        # Add state field
        try:
            db.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS state VARCHAR(100)"))
            print("   ✓ Added state column")
        except Exception as e:
            print(f"   - State column: {e}")
        
        # Add pincode field
        try:
            db.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS pincode VARCHAR(10)"))
            print("   ✓ Added pincode column")
        except Exception as e:
            print(f"   - Pincode column: {e}")
        
        db.commit()
        
        print("\n" + "="*50)
        print("✅ Address fields added successfully!")
        print("="*50)
        
        # Verify columns
        print("\n4. Verifying columns...")
        result = db.execute(text("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'users'
            ORDER BY ordinal_position
        """))
        columns = [row[0] for row in result]
        print(f"   Columns: {', '.join(columns)}")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    add_address_fields()
