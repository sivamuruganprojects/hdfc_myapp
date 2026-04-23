"""Find Bala user and account"""
from app.database import SessionLocal
from app.models.user import User
from app.models.account import Account

db = SessionLocal()

# Find Bala user
bala = db.query(User).filter(User.name.ilike('%bala%')).first()

if bala:
    print(f"User Found: {bala.name}")
    print(f"Customer ID: {bala.customer_id}")
    print(f"Email: {bala.email}")
    print(f"City: {bala.city}")
    
    # Find account
    account = db.query(Account).filter(Account.customer_id == bala.customer_id).first()
    if account:
        print(f"Account Number: {account.account_number}")
        print(f"Balance: ₹{account.balance}")
    else:
        print("No account found for Bala")
else:
    print("Bala user not found")
    print("\nAvailable users:")
    users = db.query(User).all()
    for u in users:
        print(f"  - {u.name} (Customer ID: {u.customer_id})")

db.close()
