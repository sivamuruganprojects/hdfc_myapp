"""Create Bala user with account"""
from app.database import SessionLocal
from app.models.user import User
from app.models.account import Account
from datetime import datetime
import random

db = SessionLocal()

# Check if Bala already exists
existing = db.query(User).filter(User.name == "Bala").first()
if existing:
    print(f"Bala user already exists with Customer ID: {existing.customer_id}")
    db.close()
    exit(0)

# Create Bala user
customer_id = str(random.randint(100000000, 999999999))
bala_user = User(
    customer_id=customer_id,
    name="Bala",
    email="bala@example.com",
    password="$2b$12$9kzJgLz71oJe4gprCILmOOVEcl/2zFazikTYYmOK6f6m6skmt.8IG",  # "bala123"
    door_number="45",
    street_address="Anna Nagar Main Road",
    landmark="Near Round Tana",
    area="Anna Nagar",
    city="Chennai",
    state="Tamil Nadu",
    pincode="600040",
    phone="9876543210",
    created_at=datetime.utcnow()
)

db.add(bala_user)
db.flush()

# Create account for Bala
account_number = f"501001{random.randint(10000000, 99999999)}"
bala_account = Account(
    account_number=account_number,
    customer_id=customer_id,
    account_type="SAVINGS",
    balance=50000.00,  # Starting balance
    status="ACTIVE",
    created_at=datetime.utcnow()
)

db.add(bala_account)
db.commit()

print("✅ Bala user created successfully!")
print(f"Name: Bala")
print(f"Customer ID: {customer_id}")
print(f"Email: bala@example.com")
print(f"Password: bala123")
print(f"Account Number: {account_number}")
print(f"Initial Balance: ₹50,000.00")

db.close()
