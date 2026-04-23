"""Verify imported transactions"""
from app.database import SessionLocal
from app.models.transaction import Transaction
from sqlalchemy import func

db = SessionLocal()

account = "50100186089670"
count = db.query(func.count(Transaction.id)).filter(
    Transaction.account_number == account
).scalar()

print(f"Total transactions for account {account}: {count}")

if count > 0:
    first = db.query(Transaction).filter(
        Transaction.account_number == account
    ).order_by(Transaction.transaction_date.asc()).first()
    
    last = db.query(Transaction).filter(
        Transaction.account_number == account
    ).order_by(Transaction.transaction_date.desc()).first()
    
    print(f"First transaction: {first.transaction_date.strftime('%Y-%m-%d')} - {first.description}")
    print(f"Last transaction: {last.transaction_date.strftime('%Y-%m-%d')} - {last.description}")
    
    # Check balance
    print(f"Last balance: ₹{last.balance}")

db.close()
