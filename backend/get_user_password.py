"""Get user password by customer ID"""
import sys
from sqlalchemy import text
from app.database import SessionLocal

def get_user_password(customer_id):
    """Get password for a specific customer ID"""
    db = SessionLocal()
    
    try:
        print(f"Looking up customer ID: {customer_id}")
        print("="*60)
        
        # Query user by customer_id
        result = db.execute(text("""
            SELECT customer_id, name, email, password, phone, city
            FROM users
            WHERE customer_id = :customer_id
        """), {"customer_id": customer_id})
        
        user = result.fetchone()
        
        if not user:
            print(f"❌ Customer ID '{customer_id}' not found in database")
            print("\nTip: Check admin panel for valid customer IDs:")
            print("     http://127.0.0.1:8000/admin-users")
            return
        
        print("✅ User Found!")
        print("="*60)
        print(f"Customer ID: {user[0]}")
        print(f"Name:        {user[1]}")
        print(f"Email:       {user[2] or 'N/A'}")
        print(f"Password:    {user[3]}")
        print(f"Phone:       {user[4] or 'N/A'}")
        print(f"City:        {user[5] or 'N/A'}")
        print("="*60)
        
        print("\n📋 Login Credentials:")
        print(f"   Customer ID: {user[0]}")
        print(f"   Password:    {user[3]}")
        
        print("\n🔗 Login URL:")
        print("   http://127.0.0.1:8000/login2")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    if len(sys.argv) > 1:
        customer_id = sys.argv[1]
    else:
        customer_id = "50100604177673"  # Default customer ID
    
    get_user_password(customer_id)
