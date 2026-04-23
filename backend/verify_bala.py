"""Verify Bala's account setup"""
from app.database import SessionLocal
from app.models.user import User
from app.models.account import Account
from app.models.transaction import Transaction
from sqlalchemy import func

db = SessionLocal()

# Get Bala user
bala = db.query(User).filter(User.name == "Bala").first()
if not bala:
    print("❌ Bala user not found!")
    db.close()
    exit(1)

print("=" * 60)
print("BALA ACCOUNT VERIFICATION")
print("=" * 60)

print(f"\n👤 USER DETAILS:")
print(f"   Name: {bala.name}")
print(f"   Customer ID: {bala.customer_id}")
print(f"   Email: {bala.email}")
print(f"   Phone: {bala.phone}")
print(f"   Address: {bala.door_number}, {bala.street_address}")
print(f"   City: {bala.city}, {bala.state} - {bala.pincode}")

# Get account
account = db.query(Account).filter(Account.customer_id == bala.customer_id).first()
if not account:
    print("\n❌ Account not found!")
    db.close()
    exit(1)

print(f"\n💳 ACCOUNT DETAILS:")
print(f"   Account Number: {account.account_number}")
print(f"   Account Type: {account.account_type}")
print(f"   Status: {account.status}")
print(f"   Balance: ₹{account.balance:,.2f}")

# Get transaction stats
txn_count = db.query(func.count(Transaction.id)).filter(
    Transaction.account_number == account.account_number
).scalar()

if txn_count == 0:
    print("\n❌ No transactions found!")
    db.close()
    exit(1)

print(f"\n📊 TRANSACTION STATISTICS:")
print(f"   Total Transactions: {txn_count}")

# First and last transaction
first_txn = db.query(Transaction).filter(
    Transaction.account_number == account.account_number
).order_by(Transaction.transaction_date.asc()).first()

last_txn = db.query(Transaction).filter(
    Transaction.account_number == account.account_number
).order_by(Transaction.transaction_date.desc()).first()

print(f"   First Transaction: {first_txn.transaction_date.strftime('%d-%b-%Y')}")
print(f"   Last Transaction: {last_txn.transaction_date.strftime('%d-%b-%Y')}")

# Credit/Debit totals
total_credits = db.query(func.sum(Transaction.credit_amount)).filter(
    Transaction.account_number == account.account_number
).scalar() or 0

total_debits = db.query(func.sum(Transaction.debit_amount)).filter(
    Transaction.account_number == account.account_number
).scalar() or 0

print(f"   Total Credits: ₹{total_credits:,.2f}")
print(f"   Total Debits: ₹{total_debits:,.2f}")
print(f"   Net: ₹{(total_credits - total_debits):,.2f}")

# Sample transactions
print(f"\n📝 SAMPLE TRANSACTIONS (First 5):")
sample_txns = db.query(Transaction).filter(
    Transaction.account_number == account.account_number
).order_by(Transaction.transaction_date.asc()).limit(5).all()

for txn in sample_txns:
    date_str = txn.transaction_date.strftime('%d-%b-%Y')
    if txn.credit_amount > 0:
        print(f"   {date_str} | CR ₹{txn.credit_amount:>10,.2f} | {txn.description[:40]}")
    else:
        print(f"   {date_str} | DR ₹{txn.debit_amount:>10,.2f} | {txn.description[:40]}")

print("\n" + "=" * 60)
print("✅ VERIFICATION COMPLETE - ALL DATA PRESENT")
print("=" * 60)
print(f"\n🔐 LOGIN CREDENTIALS:")
print(f"   Customer ID: {bala.customer_id}")
print(f"   Password: bala123")
print("=" * 60)

db.close()
