"""Create accounts and beneficiaries tables in PostgreSQL"""
from sqlalchemy import text
from app.database import SessionLocal, engine
from app.models import Account, Beneficiary, Transaction

def create_tables():
    """Create accounts, beneficiaries tables"""
    db = SessionLocal()
    
    try:
        print("Creating admin tables in PostgreSQL...")
        
        # Create accounts table
        print("\n1. Creating accounts table...")
        db.execute(text("""
            CREATE TABLE IF NOT EXISTS accounts (
                account_number VARCHAR(50) PRIMARY KEY,
                customer_id VARCHAR(50) NOT NULL,
                account_type VARCHAR(50) DEFAULT 'SAVINGS',
                balance NUMERIC(15, 2) DEFAULT 0.00,
                status VARCHAR(20) DEFAULT 'ACTIVE',
                branch VARCHAR(100) DEFAULT 'R.K.SALAI',
                ifsc_code VARCHAR(20) DEFAULT 'HDFC0001097',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (customer_id) REFERENCES users(customer_id)
            )
        """))
        print("   ✓ Accounts table created")
        
        # Create beneficiaries table
        print("\n2. Creating beneficiaries table...")
        db.execute(text("""
            CREATE TABLE IF NOT EXISTS beneficiaries (
                id VARCHAR(50) PRIMARY KEY,
                customer_id VARCHAR(50) NOT NULL,
                beneficiary_name VARCHAR(100) NOT NULL,
                beneficiary_account VARCHAR(50) NOT NULL,
                beneficiary_ifsc VARCHAR(20) NOT NULL,
                beneficiary_bank VARCHAR(100),
                nickname VARCHAR(50),
                status VARCHAR(20) DEFAULT 'ACTIVE',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (customer_id) REFERENCES users(customer_id)
            )
        """))
        print("   ✓ Beneficiaries table created")
        
        # Update transactions table to add new columns
        print("\n3. Updating transactions table...")
        try:
            db.execute(text("ALTER TABLE transactions ADD COLUMN IF NOT EXISTS balance NUMERIC(15, 2) DEFAULT 0.00"))
            print("   ✓ Added balance column")
        except:
            print("   - Balance column already exists")
        
        try:
            db.execute(text("ALTER TABLE transactions ADD COLUMN IF NOT EXISTS to_account VARCHAR(50)"))
            print("   ✓ Added to_account column")
        except:
            print("   - to_account column already exists")
        
        try:
            db.execute(text("ALTER TABLE transactions ADD COLUMN IF NOT EXISTS status VARCHAR(20) DEFAULT 'SUCCESS'"))
            print("   ✓ Added status column")
        except:
            print("   - status column already exists")
        
        # Add foreign key if not exists
        try:
            db.execute(text("""
                ALTER TABLE transactions 
                ADD CONSTRAINT fk_transactions_account 
                FOREIGN KEY (account_number) REFERENCES accounts(account_number)
            """))
            print("   ✓ Added foreign key constraint")
        except:
            print("   - Foreign key already exists")
        
        db.commit()
        
        print("\n" + "="*50)
        print("✅ All tables created successfully!")
        print("="*50)
        
        # Verify tables
        print("\n4. Verifying tables...")
        result = db.execute(text("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public' 
            AND table_type = 'BASE TABLE'
        """))
        tables = [row[0] for row in result]
        print(f"   Tables: {', '.join(tables)}")
        
        print("\nNext steps:")
        print("1. Restart your Docker container or server")
        print("2. Go to: http://127.0.0.1:8000/admin-accounts")
        print("3. Create accounts with automatic ₹25,000 deposit")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_tables()
