"""Accounts API"""
from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.account import Account
from app.models.transaction import Transaction
from app.models.user import User

router = APIRouter()


@router.get("/")
async def list_accounts(customer_id: str | None = None, db: Session = Depends(get_db)):
    """
    Get accounts for a specific customer with real balances.
    Pass ?customer_id=XXXX to get that user's accounts.
    """
    if not customer_id:
        return {"accounts": []}

    # Get user details for holder name
    user = db.query(User).filter(User.customer_id == customer_id).first()
    holder_name = user.name.upper() if user else "ACCOUNT HOLDER"

    # Get all accounts for this customer
    db_accounts = db.query(Account).filter(Account.customer_id == customer_id).all()

    accounts = []
    for acc in db_accounts:
        # Calculate real balance dynamically from transactions
        result = db.query(
            func.coalesce(func.sum(Transaction.credit_amount), 0).label('total_credits'),
            func.coalesce(func.sum(Transaction.debit_amount), 0).label('total_debits')
        ).filter(
            Transaction.account_number == acc.account_number
        ).first()

        balance = float(result.total_credits - result.total_debits) if result else float(acc.balance)

        # Build masked account number  e.g. **** **** **50 67
        num = acc.account_number
        last4 = num[-4:]
        masked = "**** **** **" + last4[:2] + " " + last4[2:]

        accounts.append({
            "id": acc.account_number,
            "account_number": acc.account_number,
            "masked_number": masked,
            "account_type": acc.account_type + " A/C" if "A/C" not in acc.account_type else acc.account_type,
            "holder_name": holder_name,
            "available_balance": balance,
            "currency": "₹",
            "status": acc.status,
            "branch": acc.branch,
            "ifsc_code": acc.ifsc_code,
        })

    return {"accounts": accounts}


@router.get("/{account_id}")
async def get_account(account_id: str, db: Session = Depends(get_db)):
    """Get specific account details with dynamic balance"""
    acc = db.query(Account).filter(Account.account_number == account_id).first()
    if not acc:
        return {"error": "Account not found"}

    user = db.query(User).filter(User.customer_id == acc.customer_id).first()
    holder_name = user.name.upper() if user else "ACCOUNT HOLDER"

    result = db.query(
        func.coalesce(func.sum(Transaction.credit_amount), 0).label('total_credits'),
        func.coalesce(func.sum(Transaction.debit_amount), 0).label('total_debits')
    ).filter(
        Transaction.account_number == account_id
    ).first()

    balance = float(result.total_credits - result.total_debits) if result else float(acc.balance)

    num = acc.account_number
    last4 = num[-4:]
    masked = "**** **** **" + last4[:2] + " " + last4[2:]

    return {
        "id": acc.account_number,
        "account_number": acc.account_number,
        "masked_number": masked,
        "account_type": acc.account_type + " A/C" if "A/C" not in acc.account_type else acc.account_type,
        "holder_name": holder_name,
        "available_balance": balance,
        "currency": "₹",
        "status": acc.status,
        "branch": acc.branch,
        "ifsc_code": acc.ifsc_code,
    }