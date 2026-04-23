"""Setup Admin Database Tables"""
from app.database import Base, engine, SessionLocal
from app.models import User, Account, Transaction, Beneficiary

def setup_database():
    """Create all database tables"""
    print("Creating database tables...")
    
    try:
        # Create all tables
        Base.metadata.create_all(bind=engine)
        print("✓ Database tables created successfully!")
        
        # Check if tables exist
        db = SessionLocal()
        try:
            user_count = db.query(User).count()
            account_count = db.query(Account).count()
            transaction_count = db.query(Transaction).count()
            beneficiary_count = db.query(Beneficiary).count()
            
            print(f"\nCurrent Database Status:")
            print(f"  Users: {user_count}")
            print(f"  Accounts: {account_count}")
            print(f"  Transactions: {transaction_count}")
            print(f"  Beneficiaries: {beneficiary_count}")
            
            if user_count == 0:
                print("\n⚠ No users found. You can create users from the admin panel.")
                print("   Go to: http://127.0.0.1:8000/admin-login")
                print("   Login with: admin / admin123")
            
        finally:
            db.close()
            
    except Exception as e:
        print(f"✗ Error: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure you're in the backend directory")
        print("2. Check if database file exists")
        print("3. Try deleting the database file and running again")

if __name__ == "__main__":
    setup_database()
