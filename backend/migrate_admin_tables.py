"""Migrate database to add admin tables"""
import sys
from sqlalchemy import inspect, text
from app.database import Base, engine, SessionLocal

def check_table_exists(table_name):
    """Check if a table exists"""
    inspector = inspect(engine)
    return table_name in inspector.get_table_names()

def migrate_database():
    """Add new columns and tables for admin functionality"""
    print("=" * 50)
    print("HDFC Bank Admin - Database Migration")
    print("=" * 50)
    
    db = SessionLocal()
    
    try:
        # Check existing tables
        print("\n1. Checking existing tables...")
        inspector = inspect(engine)
        existing_tables = inspector.get_table_names()
        print(f"   Found tables: {', '.join(existing_tables)}")
        
        # Add missing columns to users table if it exists
        if 'users' in existing_tables:
            print("\n2. Updating users table...")
            try:
                # Check if columns exist
                columns = [col['name'] for col in inspector.get_columns('users')]
                
                # Add missing columns
                if 'phone' not in columns:
                    db.execute(text("ALTER TABLE users ADD COLUMN phone VARCHAR(20)"))
                    print("   ✓ Added 'phone' column")
                
                if 'address' not in columns:
                    db.execute(text("ALTER TABLE users ADD COLUMN address VARCHAR(255)"))
                    print("   ✓ Added 'address' column")
                
                if 'status' not in columns:
                    db.execute(text("ALTER TABLE users ADD COLUMN status VARCHAR(20) DEFAULT 'ACTIVE'"))
                    print("   ✓ Added 'status' column")
                
                db.commit()
                print("   ✓ Users table updated")
            except Exception as e:
                print(f"   ⚠ Warning: {e}")
                db.rollback()
        
        # Create all tables (will skip existing ones)
        print("\n3. Creating new tables...")
        Base.metadata.create_all(bind=engine)
        print("   ✓ All tables created/verified")
        
        # Verify tables
        print("\n4. Verifying tables...")
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        
        required_tables = ['users', 'accounts', 'beneficiaries', 'transactions']
        for table in required_tables:
            if table in tables:
                print(f"   ✓ {table}")
            else:
                print(f"   ✗ {table} - MISSING!")
        
        # Show counts
        print("\n5. Current data:")
        from app.models import User, Account, Transaction, Beneficiary
        
        user_count = db.query(User).count()
        account_count = db.query(Account).count()
        transaction_count = db.query(Transaction).count()
        beneficiary_count = db.query(Beneficiary).count()
        
        print(f"   Users: {user_count}")
        print(f"   Accounts: {account_count}")
        print(f"   Transactions: {transaction_count}")
        print(f"   Beneficiaries: {beneficiary_count}")
        
        print("\n" + "=" * 50)
        print("✅ Migration completed successfully!")
        print("=" * 50)
        print("\nNext steps:")
        print("1. Restart server: uvicorn app.main:app --reload")
        print("2. Access admin: http://127.0.0.1:8000/admin-login")
        print("3. Login with: admin / admin123")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure no other process is using the database")
        print("2. Check if you have write permissions")
        print("3. Try deleting the database file and running again")
        db.rollback()
        sys.exit(1)
    finally:
        db.close()

if __name__ == "__main__":
    migrate_database()
