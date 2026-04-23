"""Create user Bala Chandran with account and 70 transactions"""

import random
import string
from datetime import datetime, timedelta
from decimal import Decimal

from app.database import SessionLocal
from app.models.account import Account
from app.models.transaction import Transaction
from app.models.user import User

# ── Fixed credentials ──────────────────────────────────────────────────────────
CUSTOMER_ID  = "".join(random.choices(string.digits, k=9))
PASSWORD     = "bala123"
ACCOUNT_NUM  = "50100" + "".join(random.choices(string.digits, k=9))


def generate_ref(prefix="TXN"):
    ts  = datetime.now().strftime("%Y%m%d%H%M%S")
    rnd = random.randint(1000, 9999)
    return f"{prefix}{ts}{rnd}"


TRANSACTION_TEMPLATES = [
    # (type,    description,                          min,    max)
    ("credit", "Salary Credit",                      40000,  55000),
    ("credit", "Freelance Payment Received",          5000,  20000),
    ("credit", "UPI Credit - Transfer Received",      1000,   8000),
    ("credit", "Interest Credit",                       50,    300),
    ("credit", "Cashback Credit",                      100,    500),
    ("credit", "Refund - Online Purchase",             300,   3000),
    ("credit", "NEFT Credit",                         2000,  10000),
    ("debit",  "ATM Cash Withdrawal",                 2000,   5000),
    ("debit",  "Online Shopping - Amazon",             500,   4000),
    ("debit",  "Online Shopping - Flipkart",           400,   3500),
    ("debit",  "Electricity Bill Payment",            1200,   3500),
    ("debit",  "Water Bill Payment",                   300,    800),
    ("debit",  "Mobile Recharge",                      199,    599),
    ("debit",  "DTH Recharge",                         300,    600),
    ("debit",  "Broadband Bill Payment",               500,   1200),
    ("debit",  "Restaurant Payment",                   400,   2000),
    ("debit",  "Swiggy / Zomato Order",                200,    900),
    ("debit",  "Grocery Shopping",                     800,   3000),
    ("debit",  "Fuel Payment",                        1000,   2500),
    ("debit",  "Uber / Ola Cab",                       150,    600),
    ("debit",  "Netflix Subscription",                 199,    649),
    ("debit",  "Spotify Premium",                      119,    119),
    ("debit",  "Insurance Premium - LIC",             3000,   8000),
    ("debit",  "Home Loan EMI",                       8000,  15000),
    ("debit",  "Credit Card Payment",                 2000,  10000),
    ("debit",  "Medical / Pharmacy",                   200,   2000),
    ("debit",  "School / College Fees",               5000,  15000),
    ("debit",  "NEFT Transfer",                       1000,   8000),
    ("debit",  "UPI Debit - Payment Sent",             200,   3000),
    ("debit",  "Gym Membership",                       500,   1500),
]


def create_user(db):
    existing = db.query(User).filter(User.customer_id == CUSTOMER_ID).first()
    if existing:
        print(f"[!] Customer ID {CUSTOMER_ID} already exists — skipping user creation.")
        return existing

    user = User(
        customer_id   = CUSTOMER_ID,
        password      = PASSWORD,
        name          = "Bala Chandran",
        email         = "bala.chandran@example.com",
        phone         = "9876500001",
        door_number   = "12",
        street_address= "Anna Salai",
        landmark      = "Near Anna Flyover",
        area          = "Teynampet",
        city          = "Chennai",
        state         = "Tamil Nadu",
        pincode       = "600018",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    print(f"[OK] User created: Bala Chandran  |  Customer ID: {CUSTOMER_ID}")
    return user


def create_account(db):
    existing = db.query(Account).filter(Account.account_number == ACCOUNT_NUM).first()
    if existing:
        print(f"[!] Account {ACCOUNT_NUM} already exists — skipping account creation.")
        return existing

    account = Account(
        account_number = ACCOUNT_NUM,
        customer_id    = CUSTOMER_ID,
        account_type   = "SAVINGS",
        balance        = Decimal("0.00"),
        status         = "ACTIVE",
        branch         = "R.K.SALAI",
        ifsc_code      = "HDFC0001097",
    )
    db.add(account)
    db.commit()
    db.refresh(account)
    print(f"[OK] Account created: {ACCOUNT_NUM}")
    return account


def create_transactions(db):
    end_date   = datetime.now()
    start_date = end_date - timedelta(days=365)

    current_balance = Decimal("0.00")

    # Opening deposit
    opening = Transaction(
        transaction_date = start_date,
        description      = "Account Opening Deposit",
        debit_amount     = Decimal("0.00"),
        credit_amount    = Decimal("50000.00"),
        balance          = Decimal("50000.00"),
        transaction_type = "credit",
        reference_id     = generate_ref("INIT"),
        account_number   = ACCOUNT_NUM,
        narration        = "Initial deposit - account opening",
        status           = "SUCCESS",
    )
    db.add(opening)
    current_balance = Decimal("50000.00")
    print(f"\n  1. {start_date.date()} | Account Opening Deposit | +₹50,000.00 | Bal: ₹{current_balance:,.2f}")

    count      = 1
    cur_date   = start_date + timedelta(days=random.randint(2, 5))
    # Ensure at least 1 salary per month
    salary_months = set()

    while count < 70 and cur_date <= end_date:
        month_key = (cur_date.year, cur_date.month)

        # Force salary credit if not yet this month and we still have room
        if month_key not in salary_months and random.random() < 0.4:
            txn_type    = "credit"
            description = "Salary Credit"
            amount      = Decimal(str(round(random.uniform(40000, 55000), 2)))
            salary_months.add(month_key)
        else:
            txn_type, description, mn, mx = random.choice(TRANSACTION_TEMPLATES)
            amount = Decimal(str(round(random.uniform(mn, mx), 2)))

        # Prevent negative balance
        if txn_type == "debit":
            if current_balance - amount < Decimal("1000.00"):
                amount = current_balance - Decimal("1000.00")
                if amount <= 0:
                    cur_date += timedelta(days=random.randint(1, 3))
                    continue

        if txn_type == "credit":
            current_balance += amount
            debit_amt  = Decimal("0.00")
            credit_amt = amount
        else:
            current_balance -= amount
            debit_amt  = amount
            credit_amt = Decimal("0.00")

        txn = Transaction(
            transaction_date = cur_date,
            description      = description,
            debit_amount     = debit_amt,
            credit_amount    = credit_amt,
            balance          = current_balance,
            transaction_type = txn_type,
            reference_id     = generate_ref("TXN"),
            account_number   = ACCOUNT_NUM,
            narration        = f"{description} - {cur_date.strftime('%B %Y')}",
            status           = "SUCCESS",
        )
        db.add(txn)
        count += 1

        sign = "+" if txn_type == "credit" else "-"
        print(f"  {count:2}. {cur_date.date()} | {description[:35]:<35} | {sign}₹{amount:>10,.2f} | Bal: ₹{current_balance:,.2f}")

        cur_date += timedelta(days=random.randint(1, 8))

    # Update account balance
    account = db.query(Account).filter(Account.account_number == ACCOUNT_NUM).first()
    account.balance = current_balance
    db.commit()

    print(f"\n[OK] {count} transactions created successfully!")
    print(f"[OK] Final account balance: ₹{current_balance:,.2f}")
    return count


def main():
    print("=" * 65)
    print("  Creating User: Bala Chandran")
    print("=" * 65)

    db = SessionLocal()
    try:
        create_user(db)
        create_account(db)

        print(f"\nCreating 70 transactions for account {ACCOUNT_NUM} ...")
        print("-" * 65)
        create_transactions(db)

    except Exception as e:
        print(f"\n[X] Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

    print("\n" + "=" * 65)
    print("  LOGIN CREDENTIALS")
    print("=" * 65)
    print(f"  Name        : Bala Chandran")
    print(f"  Customer ID : {CUSTOMER_ID}")
    print(f"  Password    : {PASSWORD}")
    print(f"  Account No  : {ACCOUNT_NUM}")
    print(f"  Login URL   : http://127.0.0.1:8000/login2")
    print("=" * 65)


if __name__ == "__main__":
    main()
