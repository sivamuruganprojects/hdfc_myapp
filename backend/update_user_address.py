"""Update user address for account owner"""

from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.account import Account
from app.models.user import User


def update_user_address():
    """Update address for user who owns account 50100186089670"""
    
    db = SessionLocal()
    
    try:
        account_number = "50100186089670"
        
        # Find the account
        account = db.query(Account).filter(Account.account_number == account_number).first()
        
        if not account:
            print(f"❌ Account {account_number} not found!")
            return
        
        print(f"✓ Found account: {account_number}")
        print(f"  Customer ID: {account.customer_id}")
        
        # Find the user
        user = db.query(User).filter(User.customer_id == account.customer_id).first()
        
        if not user:
            print(f"❌ User with customer ID {account.customer_id} not found!")
            return
        
        print(f"✓ Found user: {user.name}")
        print(f"  Current address: {user.street_address or 'Not set'}")
        
        # Update address
        user.door_number = "D 323"
        user.street_address = "AMARPRAKASH TEMPLE WAVES"
        user.landmark = "KUNDRATHUR ROAD"
        user.area = "THIRUMUDI VAKKAM"
        user.city = "KANCHEEPURAM"
        user.state = "TAMIL NADU"
        user.pincode = "600044"
        
        db.commit()
        
        print(f"\n✅ Address updated successfully!")
        print(f"  Door Number: {user.door_number}")
        print(f"  Street: {user.street_address}")
        print(f"  Landmark: {user.landmark}")
        print(f"  Area: {user.area}")
        print(f"  City: {user.city}")
        print(f"  State: {user.state}")
        print(f"  Pincode: {user.pincode}")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    print("=" * 70)
    print("Updating User Address")
    print("=" * 70)
    update_user_address()
    print("=" * 70)
