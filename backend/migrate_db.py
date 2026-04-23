"""Database migration script to add debit_amount and credit_amount columns"""
from sqlalchemy import text
from app.database import engine, SessionLocal
from app.models.transaction import Transaction

def migrate_database():
    """Add debit_amount and credit_amount columns to transactions table"""
    
    db = SessionLocal()
    
    try:
        print("Starting database migration...")
        
        # Check if columns already exist
        result = db.execute(text("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name='transactions' 
            AND column_name IN ('debit_amount', 'credit_amount')
        """))
        existing_columns = [row[0] for row in result]
        
        if 'debit_amount' not in existing_columns:
            print("Adding debit_amount column...")
            db.execute(text("""
                ALTER TABLE transactions 
                ADD COLUMN debit_amount NUMERIC(14, 2) DEFAULT 0
            """))
            db.commit()
            print("✓ Added debit_amount column")
        else:
            print("✓ debit_amount column already exists")
        
        if 'credit_amount' not in existing_columns:
            print("Adding credit_amount column...")
            db.execute(text("""
                ALTER TABLE transactions 
                ADD COLUMN credit_amount NUMERIC(14, 2) DEFAULT 0
            """))
            db.commit()
            print("✓ Added credit_amount column")
        else:
            print("✓ credit_amount column already exists")
        
        # Migrate existing data
        print("Migrating existing transaction data...")
        db.execute(text("""
            UPDATE transactions 
            SET debit_amount = CASE WHEN type = 'debit' THEN amount ELSE 0 END,
                credit_amount = CASE WHEN type = 'credit' THEN amount ELSE 0 END
            WHERE debit_amount = 0 AND credit_amount = 0
        """))
        db.commit()
        print("✓ Migrated existing data")
        
        print("Database migration completed successfully!")
        
    except Exception as e:
        print(f"Error during migration: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    migrate_database()
