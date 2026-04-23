"""Create beneficiaries for each user with other users"""
from sqlalchemy import text
from datetime import datetime
from app.database import SessionLocal
from app.models.beneficiary import Beneficiary
from app.models.user import User
from app.models.account import Account
import random
import string

def generate_beneficiary_id():
    """Generate beneficiary ID"""
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    random_suffix = ''.join(random.choices(string.digits, k=4))
    return f"BEN{timestamp}{random_suffix}"

def create_beneficiaries():
    """Create beneficiaries for each user with other users"""
    db = SessionLocal()
    
    try:
        print("Creating beneficiaries for users...")
        print("="*80)
        
        # Get all users with their accounts
        users = db.query(User).all()
        
        if len(users) < 2:
            print("❌ Need at least 2 users to create beneficiaries")
            return
        
        # Get all accounts
        accounts = db.query(Account).all()
        
        # Create a mapping of customer_id to account info
        customer_accounts = {}
        for account in accounts:
            if account.customer_id not in customer_accounts:
                customer_accounts[account.customer_id] = []
            customer_accounts[account.customer_id].append({
                "account_number": account.account_number,
                "account_type": account.account_type
            })
        
        created_beneficiaries = []
        
        # For each user, add other users as beneficiaries
        for user in users:
            if user.customer_id not in customer_accounts:
                print(f"⚠️  {user.name} has no account, skipping...")
                continue
            
            print(f"\n👤 Creating beneficiaries for {user.name} ({user.customer_id}):")
            print("-"*80)
            
            # Add all other users as beneficiaries
            for other_user in users:
                if other_user.customer_id == user.customer_id:
                    continue  # Skip self
                
                if other_user.customer_id not in customer_accounts:
                    continue  # Skip users without accounts
                
                # Get the first account of the other user
                other_account = customer_accounts[other_user.customer_id][0]
                
                # Create beneficiary
                beneficiary_id = generate_beneficiary_id()
                
                beneficiary = Beneficiary(
                    id=beneficiary_id,
                    customer_id=user.customer_id,
                    beneficiary_name=other_user.name,
                    beneficiary_account=other_account["account_number"],
                    beneficiary_ifsc="HDFC0001097",
                    beneficiary_bank="HDFC Bank",
                    nickname=other_user.name.split()[0],  # First name as nickname
                    status="ACTIVE",
                    created_at=datetime.utcnow()
                )
                
                db.add(beneficiary)
                
                created_beneficiaries.append({
                    "user_name": user.name,
                    "user_id": user.customer_id,
                    "beneficiary_name": other_user.name,
                    "beneficiary_account": other_account["account_number"]
                })
                
                print(f"   ✅ Added {other_user.name} ({other_account['account_number']})")
        
        db.commit()
        
        print("\n" + "="*80)
        print(f"✅ Successfully created {len(created_beneficiaries)} beneficiary relationship(s)")
        print("="*80)
        
        # Summary by user
        print("\n📋 Beneficiaries Summary:")
        print("="*80)
        
        for user in users:
            user_beneficiaries = [b for b in created_beneficiaries if b["user_id"] == user.customer_id]
            if user_beneficiaries:
                print(f"\n👤 {user.name} ({user.customer_id}) can transfer to:")
                for ben in user_beneficiaries:
                    print(f"   → {ben['beneficiary_name']} ({ben['beneficiary_account']})")
        
        print("\n" + "="*80)
        print("💡 Next Steps:")
        print("="*80)
        print("   1. Login: http://127.0.0.1:8000/login2")
        print("   2. Password: test")
        print("   3. Go to Transfers page")
        print("   4. Select beneficiary from dropdown")
        print("   5. Enter amount and narration")
        print("   6. Complete transfer")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_beneficiaries()
