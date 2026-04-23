"""Add narration field to transactions table"""
from sqlalchemy import text
from app.database import SessionLocal

def add_narration_field():
    """Add narration field to transactions table"""
    db = SessionLocal()
    
    try:
        print("Adding narration field to transactions table...")
        
        # Add narration field
        try:
            db.execute(text("ALTER TABLE transactions ADD COLUMN IF NOT EXISTS narration VARCHAR(500)"))
            print("   ✓ Added narration column")
        except Exception as e:
            print(f"   - Narration column: {e}")
        
        db.commit()
        
        print("\n" + "="*50)
        print("✅ Narration field added successfully!")
        print("="*50)
        
        # Verify columns
        print("\nVerifying columns...")
        result = db.execute(text("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'transactions'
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
    add_narration_field()
