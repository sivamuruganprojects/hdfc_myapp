"""Find account owner by account number"""
import sys
from sqlalchemy import text
from app.database import SessionLocal

def find_account_owner(account_number):
    """Find the customer who owns an account"""
    db = SessionLocal()
    
    try:
        print(f"Looking up account number: {account_number}")
        print("="*80)
        
        # Query account and join with user
        result = db.execute(text("""
            SELECT 
                a.account_number,
                a.customer_id,
                a.account_type,
                a.balance,
                a.status,
                u.name,
                u.email,
                u.password,
                u.phone
            FROM accounts a
            LEFT JOIN users u ON a.customer_id = u.customer_id
            WHERE a.account_number = :account_number
        """), {"account_number": account_number})
        
        account = result.fetchone()
        
        if not account:
            print(f"❌ Account number '{account_number}' not found in database")
            print("\nTip: Check admin panel for valid accounts:")
            print("     http://127.0.0.1:8000/admin-accounts")
            return
        
        print("✅ Account Found!")
        print("="*80)
        print(f"Account Number:  {account[0]}")
        print(f"Customer ID:     {account[1]}")
        print(f"Account Type:    {account[2]}")
        print(f"Balance:         ₹{float(account[3]):,.2f}")
        print(f"Status:          {account[4]}")
        print("="*80)
        
        if account[5]:  # If user exists
            print("\n👤 Account Owner Details:")
            print(f"   Name:         {account[5]}")
            print(f"   Email:        {account[6] or 'N/A'}")
            print(f"   Phone:        {account[8] or 'N/A'}")
            print("="*80)
            
            print("\n📋 Login Credentials:")
            print(f"   Customer ID:  {account[1]}")
            print(f"   Password:     {account[7]}")
            print("\n🔗 Login URL:")
            print("   http://127.0.0.1:8000/login2")
        else:
            print("\n⚠️ Warning: User record not found for this customer ID")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    if len(sys.argv) > 1:
        account_number = sys.argv[1]
    else:
        account_number = "50100604177673"  # Default
    
    find_account_owner(account_number)
