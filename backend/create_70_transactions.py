"""Create 70 transactions for customer 823806667, account 50100233127620"""

import sys
from datetime import datetime, timedelta
from decimal import Decimal
import random

from sqlalchemy.orm import Session
from app.database import SessionLocal, engine
from app.models.transaction import Transaction
from app.models.account import Account
from app.models.user import User


def generate_reference_id(prefix="TXN"):
    """Generate a unique reference ID"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_num = random.randint(1000, 9999)
    return f"{prefix}{timestamp}{random_num}"


def create_transactions_for_account(db: Session, account_number: str, count: int = 70):
    """Create transactions for account spanning from last year to current month"""

    # Check if account exists
    account = db.query(Account).filter(Account.account_number == account_number).first()
    if not account:
        print(f"[X] Account {account_number} not found!")
        print("   Please ensure the account exists. Create it via create_accounts_for_users.py if needed.")
        return False

    print(f"[OK] Found account: {account_number}")
    print(f"  Customer ID: {account.customer_id}")
    print(f"  Current balance: Rs.{account.balance}")

    # Define date range: last year to current month
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365)

    print(f"\nCreating {count} transactions from {start_date.date()} to {end_date.date()}")

    transaction_types = [
        ("credit", "Salary Credit", 25000, 35000),
        ("credit", "Interest Credit", 50, 200),
        ("credit", "Refund Credit", 500, 2000),
        ("credit", "Transfer from Friend", 1000, 5000),
        ("credit", "UPI Credit", 500, 3000),
        ("debit", "ATM Withdrawal", 2000, 5000),
        ("debit", "Online Shopping", 500, 3000),
        ("debit", "Utility Bill Payment", 1000, 3000),
        ("debit", "Restaurant Payment", 300, 1500),
        ("debit", "Grocery Shopping", 1000, 3000),
        ("debit", "Fuel Payment", 1000, 2500),
        ("debit", "Mobile Recharge", 200, 500),
        ("debit", "Insurance Premium", 5000, 15000),
        ("debit", "EMI Payment", 5000, 10000),
        ("debit", "Netflix Subscription", 500, 650),
    ]

    current_balance = Decimal("50000.00")

    # Initial deposit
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
        status="SUCCESS",
    )
    db.add(initial_txn)
    transactions_created = 1
    print(f"\n1. {start_date.date()} | Initial Deposit | Credit: Rs.50,000.00 | Balance: Rs.{current_balance}")

    current_date = start_date + timedelta(days=random.randint(1, 7))

    while transactions_created < count and current_date <= end_date:
        txn_type, description, min_amount, max_amount = random.choice(transaction_types)
        amount = Decimal(str(round(random.uniform(min_amount, max_amount), 2)))

        if txn_type == "credit":
            current_balance += amount
            debit_amt = Decimal("0.00")
            credit_amt = amount
        else:
            if current_balance - amount < 1000:
                amount = min(amount, current_balance - Decimal("1000.00"))
                if amount <= 0:
                    current_date += timedelta(days=random.randint(1, 3))
                    continue
            current_balance -= amount
            debit_amt = amount
            credit_amt = Decimal("0.00")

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
            status="SUCCESS",
        )
        db.add(txn)

        transactions_created += 1
        txn_display = f"Credit: Rs.{credit_amt}" if txn_type == "credit" else f"Debit: Rs.{debit_amt}"
        print(f"{transactions_created}. {current_date.date()} | {description} | {txn_display} | Balance: Rs.{current_balance}")

        current_date += timedelta(days=random.randint(1, 7))

    account.balance = current_balance
    db.commit()

    print(f"\n[OK] Successfully created {transactions_created} transactions!")
    print(f"Final account balance: Rs.{current_balance}")
    print(f"Account balance updated in database")
    return True


def ensure_account_and_user(db: Session, customer_id: str, account_number: str) -> bool:
    """Ensure user and account exist. Create if missing."""
    user = db.query(User).filter(User.customer_id == customer_id).first()
    if not user:
        print(f"[X] User/customer {customer_id} not found!")
        return False

    account = db.query(Account).filter(Account.account_number == account_number).first()
    if not account:
        print(f"Account {account_number} not found. Creating...")
        account = Account(
            account_number=account_number,
            customer_id=customer_id,
            account_type="SAVINGS",
            balance=Decimal("0.00"),
            status="ACTIVE",
            branch="R.K.SALAI",
            ifsc_code="HDFC0001097",
        )
        db.add(account)
        db.commit()
        print(f"[OK] Created account {account_number} for customer {customer_id}")
    else:
        if account.customer_id != customer_id:
            print(f"[!] Account {account_number} belongs to customer {account.customer_id}, not {customer_id}")
    return True


def main():
    customer_id = "823806667"
    account_number = "50100233127620"

    print("=" * 70)
    print(f"Creating 70 Transactions for Customer {customer_id}, Account {account_number}")
    print("=" * 70)

    db = SessionLocal()
    try:
        if ensure_account_and_user(db, customer_id, account_number):
            create_transactions_for_account(db, account_number, count=70)
    except Exception as e:
        print(f"\n[X] Error: {e}")
        import traceback

        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

    print("\n" + "=" * 70)


if __name__ == "__main__":
    main()
