"""List all users in the database"""
from sqlalchemy import text
from app.database import SessionLocal

def list_all_users():
    """List all users with their credentials"""
    db = SessionLocal()
    
    try:
        print("Fetching all users from database...")
        print("="*80)
        
        # Query all users
        result = db.execute(text("""
            SELECT customer_id, name, email, password, phone, city
            FROM users
            ORDER BY customer_id
        """))
        
        users = result.fetchall()
        
        if not users:
            print("❌ No users found in database")
            print("\nCreate users via admin panel:")
            print("   http://127.0.0.1:8000/admin-users")
            return
        
        print(f"✅ Found {len(users)} user(s)")
        print("="*80)
        
        for i, user in enumerate(users, 1):
            print(f"\n{i}. Customer ID: {user[0]}")
            print(f"   Name:        {user[1]}")
            print(f"   Email:       {user[2] or 'N/A'}")
            print(f"   Password:    {user[3]}")
            print(f"   Phone:       {user[4] or 'N/A'}")
            print(f"   City:        {user[5] or 'N/A'}")
            print(f"   Login URL:   http://127.0.0.1:8000/login2")
            print("   " + "-"*76)
        
        print("\n" + "="*80)
        print("📋 Quick Login Reference:")
        print("="*80)
        for user in users:
            print(f"Customer ID: {user[0]:20} | Password: {user[3]}")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    list_all_users()
