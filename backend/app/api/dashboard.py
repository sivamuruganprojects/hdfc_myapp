"""Dashboard API"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.user import User
from app.models.account import Account
from app.models.transaction import Transaction
from datetime import datetime

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/")
async def get_dashboard():
    return {
        "total_balance": 25000.00,
        "total_accounts": 2,
        "accounts": [
            {"account_number": "1234567890", "balance": 15000.00, "type": "savings"},
            {"account_number": "9876543210", "balance": 10000.00, "type": "current"}
        ],
        "recent_transactions": [
            {"date": "2024-02-16", "amount": 500.00, "type": "credit", "description": "Salary"},
            {"date": "2024-02-15", "amount": 200.00, "type": "debit", "description": "ATM Withdrawal"}
        ]
    }

@router.get("/user/{customer_id}")
async def get_user_dashboard(customer_id: str, db: Session = Depends(get_db)):
    """Get user dashboard data with accounts and recent transactions"""
    try:
        # Get user details
        user = db.query(User).filter(User.customer_id == customer_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Get user's accounts
        accounts = db.query(Account).filter(Account.customer_id == customer_id).all()
        
        # Calculate total balance
        total_balance = sum([float(acc.balance) for acc in accounts])
        
        # Get recent transactions from all user's accounts
        account_numbers = [acc.account_number for acc in accounts]
        recent_transactions = []
        
        if account_numbers:
            transactions = db.query(Transaction).filter(
                Transaction.account_number.in_(account_numbers)
            ).order_by(Transaction.transaction_date.desc()).limit(10).all()
            
            recent_transactions = [{
                "id": txn.id,
                "date": txn.transaction_date.isoformat() if txn.transaction_date else None,
                "description": txn.description,
                "debit_amount": float(txn.debit_amount),
                "credit_amount": float(txn.credit_amount),
                "balance": float(txn.balance) if txn.balance else 0,
                "type": txn.transaction_type,
                "reference_id": txn.reference_id,
                "account_number": txn.account_number,
                "status": txn.status
            } for txn in transactions]
        
        # Format accounts data
        accounts_data = [{
            "account_number": acc.account_number,
            "account_type": acc.account_type,
            "balance": float(acc.balance),
            "status": acc.status,
            "branch": acc.branch,
            "ifsc_code": acc.ifsc_code
        } for acc in accounts]
        
        # Build full address string from available parts
        addr_parts = [
            user.door_number or "",
            user.street_address or "",
            user.landmark or "",
            user.area or "",
            user.city or "",
            user.state or "",
        ]
        full_address = ", ".join(p for p in addr_parts if p).upper()
        if user.pincode:
            full_address += " – " + user.pincode

        # Format DOB as DD MMM YYYY (e.g. 05 Jan 1990)
        dob_formatted = ""
        if user.date_of_birth:
            dob_formatted = user.date_of_birth.strftime("%d %b %Y")

        return {
            "success": True,
            "user": {
                "customer_id": user.customer_id,
                "name": user.name,
                "email": user.email or "",
                "phone": user.phone or "",
                "date_of_birth": dob_formatted,
                "city": user.city or "",
                "state": user.state or "",
                "pincode": user.pincode or "",
                "door_number": user.door_number or "",
                "street_address": user.street_address or "",
                "landmark": user.landmark or "",
                "area": user.area or "",
                "full_address": full_address,
            },
            "total_balance": total_balance,
            "total_accounts": len(accounts),
            "accounts": accounts_data,
            "recent_transactions": recent_transactions
        }
        
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        print(f"ERROR in get_user_dashboard:\n{error_detail}")
        raise HTTPException(status_code=500, detail=str(e))

