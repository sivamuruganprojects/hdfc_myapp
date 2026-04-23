"""Create bank accounts for specific users"""
from sqlalchemy import text
from datetime import datetime
from decimal import Decimal
from app.database import SessionLocal
from app.models.account import Account
from app.models.transaction import Transaction
from app.models.user import User
import random
import string

def generate_account_number():
    """Generate random 14-digit account number"""
    return '50100' + ''.join(random.choices(string.digits, k=9))

def generate_reference_id(prefix="TXN"):
    """Generate transaction reference ID"""
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    random_suffix = ''.join(random.choices(string.digits, k=4))
    return f"{prefix}{timestamp}{random_suffix}"

def create_accounts_for_users(customer_ids):
    """Create bank accounts for specified customer IDs"""
    db = SessionLocal()
    
    try:
        print("Creating bank accounts for users...")
        print("="*80)
        
        created_accounts = []
        
        for customer_id in customer_ids:
            # Check if user exists
            user = db.query(User).filter(User.customer_id == customer_id).first()
            
            if not user:
                print(f"❌ Customer ID {customer_id} not found, skipping...")
                continue
            
            # Generate unique account number
            account_number = generate_account_number()
            while db.query(Account).filter(Account.account_number == account_number).first():
                account_number = generate_account_number()
            
            # Random initial balance between 10,000 and 50,000
            initial_balance = Decimal(str(random.randint(10000, 50000)))
            
            # Create account
            account = Account(
                account_number=account_number,
                customer_id=customer_id,
                account_type="SAVINGS",
                balance=initial_balance,
                status="ACTIVE",
                branch="R.K.SALAI",
                ifsc_code="HDFC0001097",
                created_at=datetime.utcnow()
            )
            
            db.add(account)
            db.flush()
            
            # Create initial deposit transaction
            transaction = Transaction(
                transaction_date=datetime.utcnow(),
                description="Initial Deposit - Account Opening",
                debit_amount=Decimal("0.00"),
                credit_amount=initial_balance,
                balance=initial_balance,
                transaction_type="credit",
                reference_id=generate_reference_id("INIT"),
                account_number=account_number,
                narration="Account opening deposit",
                status="SUCCESS",
                created_at=datetime.utcnow()
            )
            
            db.add(transaction)
            
            created_accounts.append({
                "customer_id": customer_id,
                "customer_name": user.name,
                "account_number": account_number,
                "balance": float(initial_balance)
            })
            
            print(f"✅ Created account for {user.name}")
            print(f"   Customer ID:    {customer_id}")
            print(f"   Account Number: {account_number}")
            print(f"   Initial Balance: ₹{float(initial_balance):,.2f}")
            print("-"*80)
        
        db.commit()
        
        print("\n" + "="*80)
        print(f"✅ Successfully created {len(created_accounts)} account(s)")
        print("="*80)
        
        print("\n📋 Account Summary:")
        print("="*80)
        
        for acc in created_accounts:
            print(f"\n👤 {acc['customer_name']}")
            print(f"   Customer ID:    {acc['customer_id']}")
            print(f"   Account Number: {acc['account_number']}")
            print(f"   Balance:        ₹{acc['balance']:,.2f}")
            print(f"   Type:           SAVINGS")
            print(f"   Status:         ACTIVE")
        
        print("\n" + "="*80)
        print("📝 Quick Reference:")
        print("="*80)
        for acc in created_accounts:
            print(f"Customer: {acc['customer_id']:12} | Account: {acc['account_number']} | Balance: ₹{acc['balance']:,.2f}")
        
        print("\n" + "="*80)
        print("💡 Next Steps:")
        print("="*80)
        print("   1. Login: http://127.0.0.1:8000/login2")
        print("   2. Use Customer ID and password 'test'")
        print("   3. View dashboard to see account balance")
        print("   4. View statement to see initial deposit transaction")
        print("   5. Add beneficiaries and make transfers")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    # Customer IDs to create accounts for
    customer_ids = [
        "803106510",
        "283390685",
        "188004437",
        "573609335",
        "630503376"
    ]
    
    create_accounts_for_users(customer_ids)
