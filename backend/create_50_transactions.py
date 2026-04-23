"""Create 50 transactions for account 50100186089670 from last year to current month"""

import sys
from datetime import datetime, timedelta
from decimal import Decimal
import random

from sqlalchemy.orm import Session
from app.database import SessionLocal, engine
from app.models.transaction import Transaction
from app.models.account import Account


def generate_reference_id(prefix="TXN"):
    """Generate a unique reference ID"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_num = random.randint(1000, 9999)
    return f"{prefix}{timestamp}{random_num}"


def create_transactions_for_account(db: Session, account_number: str):
    """Create 50 transactions spanning from last year to current month"""
    
    # Check if account exists
    account = db.query(Account).filter(Account.account_number == account_number).first()
    if not account:
        print(f"❌ Account {account_number} not found!")
        return
    
    print(f"✓ Found account: {account_number}")
    print(f"  Current balance: ₹{account.balance}")
    
    # Define date range: last year to current month
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365)  # Last year
    
    print(f"\n📅 Creating transactions from {start_date.date()} to {end_date.date()}")
    
    # Transaction types and descriptions
    transaction_types = [
        ("credit", "Salary Credit", 25000, 35000),
        ("credit", "Interest Credit", 50, 200),
        ("credit", "Refund Credit", 500, 2000),
        ("credit", "Transfer from Friend", 1000, 5000),
        ("debit", "ATM Withdrawal", 2000, 5000),
        ("debit", "Online Shopping", 500, 3000),
        ("debit", "Utility Bill Payment", 1000, 3000),
        ("debit", "Restaurant Payment", 300, 1500),
        ("debit", "Grocery Shopping", 1000, 3000),
        ("debit", "Fuel Payment", 1000, 2500),
        ("debit", "Mobile Recharge", 200, 500),
        ("debit", "Insurance Premium", 5000, 15000),
        ("debit", "EMI Payment", 5000, 10000),
    ]
    
    # Start with initial deposit
    current_balance = Decimal("50000.00")
    
    # Create initial deposit transaction (last year)
    initial_txn = Transaction(
        transaction_date=start_date,
        description="Initial Deposit",
        debit_amount=Decimal("0.00"),
        credit_amount=Decimal("50000.00"),
        balance=current_balance,
        transaction_type="credit",
        reference_id=generate_reference_id("INIT"),
        account_number=account_number,
        narration="Account opening deposit",
        status="SUCCESS"
    )
    db.add(initial_txn)
    print(f"\n1. {start_date.date()} | Initial Deposit | Credit: ₹50,000.00 | Balance: ₹{current_balance}")
    
    # Create 49 more transactions
    transactions_created = 1
    current_date = start_date + timedelta(days=random.randint(1, 7))
    
    while transactions_created < 50 and current_date <= end_date:
        # Randomly select transaction type
        txn_type, description, min_amount, max_amount = random.choice(transaction_types)
        amount = Decimal(str(round(random.uniform(min_amount, max_amount), 2)))
        
        # Calculate new balance
        if txn_type == "credit":
            current_balance += amount
            debit_amt = Decimal("0.00")
            credit_amt = amount
        else:
            # Ensure we don't go negative
            if current_balance - amount < 1000:
                # Skip this transaction or make it smaller
                amount = min(amount, current_balance - Decimal("1000.00"))
                if amount <= 0:
                    current_date += timedelta(days=random.randint(1, 3))
                    continue
            
            current_balance -= amount
            debit_amt = amount
            credit_amt = Decimal("0.00")
        
        # Create transaction
        txn = Transaction(
            transaction_date=current_date,
            description=description,
            debit_amount=debit_amt,
            credit_amount=credit_amt,
            balance=current_balance,
            transaction_type=txn_type,
            reference_id=generate_reference_id("TXN"),
            account_number=account_number,
            narration=f"{description} - {current_date.strftime('%B %Y')}",
            status="SUCCESS"
        )
        db.add(txn)
        
        transactions_created += 1
        txn_display = f"Credit: ₹{credit_amt}" if txn_type == "credit" else f"Debit: ₹{debit_amt}"
        print(f"{transactions_created}. {current_date.date()} | {description} | {txn_display} | Balance: ₹{current_balance}")
        
        # Move to next transaction date (1-7 days later)
        current_date += timedelta(days=random.randint(1, 7))
    
    # Update account balance
    account.balance = current_balance
    
    # Commit all transactions
    db.commit()
    
    print(f"\n✅ Successfully created {transactions_created} transactions!")
    print(f"📊 Final account balance: ₹{current_balance}")
    print(f"💰 Account balance updated in database")


def main():
    account_number = "50100186089670"
    
    print("=" * 70)
    print("Creating 50 Transactions for Account")
    print("=" * 70)
    
    db = SessionLocal()
    try:
        create_transactions_for_account(db, account_number)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()
    
    print("\n" + "=" * 70)


if __name__ == "__main__":
    main()
