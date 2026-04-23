"""Admin API Endpoints"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from decimal import Decimal
import random
import string

from app.database import SessionLocal
from app.models.user import User
from app.models.account import Account
from app.models.transaction import Transaction
from app.models.beneficiary import Beneficiary

router = APIRouter()

# Hardcoded admin credentials
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def generate_account_number():
    """Generate random 14-digit account number"""
    return '50100' + ''.join(random.choices(string.digits, k=9))

def generate_customer_id():
    """Generate random 9-digit customer ID"""
    return ''.join(random.choices(string.digits, k=9))

def generate_reference_id(prefix="TXN"):
    """Generate transaction reference ID"""
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    return f"{prefix}{timestamp}"

# ============ ADMIN LOGIN ============
@router.post("/admin/login")
async def admin_login(credentials: dict):
    """Admin login with hardcoded credentials"""
    username = credentials.get("username", "").strip()
    password = credentials.get("password", "").strip()
    
    if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        return {
            "success": True,
            "message": "Login successful",
            "token": "admin-token-12345",
            "user": {"username": username, "role": "admin"}
        }
    
    raise HTTPException(status_code=401, detail="Invalid admin credentials")

# ============ USER MANAGEMENT ============
@router.get("/admin/users")
async def list_users(db: Session = Depends(get_db)):
    """List all users"""
    try:
        users = db.query(User).all()
        result = []
        for u in users:
            # Count accounts manually without using relationship
            try:
                accounts_count = db.query(Account).filter(Account.customer_id == u.customer_id).count()
            except:
                accounts_count = 0
            
            result.append({
                "customer_id": u.customer_id,
                "name": u.name,
                "email": u.email or "",
                "phone": u.phone or "",
                "door_number": u.door_number or "",
                "street_address": u.street_address or "",
                "landmark": u.landmark or "",
                "area": u.area or "",
                "city": u.city or "",
                "state": u.state or "",
                "pincode": u.pincode or "",
                "created_at": u.created_at.isoformat() if u.created_at else None,
                "accounts_count": accounts_count
            })
        return result
    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        print(f"ERROR in list_users:\n{error_detail}")
        # Return empty list instead of error for now
        return []

@router.get("/admin/users/search")
async def search_users(q: str = "", db: Session = Depends(get_db)):
    """Search users by customer ID, name, email, or phone"""
    try:
        if not q:
            return []
        
        search_term = f"%{q}%"
        users = db.query(User).filter(
            (User.customer_id.ilike(search_term)) |
            (User.name.ilike(search_term)) |
            (User.email.ilike(search_term)) |
            (User.phone.ilike(search_term))
        ).limit(20).all()
        
        result = []
        for u in users:
            try:
                accounts_count = db.query(Account).filter(Account.customer_id == u.customer_id).count()
            except:
                accounts_count = 0
            
            result.append({
                "customer_id": u.customer_id,
                "name": u.name,
                "email": u.email or "",
                "phone": u.phone or "",
                "door_number": u.door_number or "",
                "street_address": u.street_address or "",
                "landmark": u.landmark or "",
                "area": u.area or "",
                "city": u.city or "",
                "state": u.state or "",
                "pincode": u.pincode or "",
                "created_at": u.created_at.isoformat() if u.created_at else None,
                "accounts_count": accounts_count
            })
        return result
    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        print(f"ERROR in search_users:\n{error_detail}")
        return []

@router.post("/admin/users")
async def create_user(user_data: dict, db: Session = Depends(get_db)):
    """Create new user"""
    try:
        customer_id = user_data.get("customer_id") or generate_customer_id()
        
        # Check if customer ID already exists
        existing = db.query(User).filter(User.customer_id == customer_id).first()
        if existing:
            raise HTTPException(status_code=400, detail="Customer ID already exists")
        
        # Create user with all fields
        user = User(
            customer_id=customer_id,
            password=user_data.get("password", "password123"),
            name=user_data["name"],
            email=user_data.get("email"),
            phone=user_data.get("phone"),
            door_number=user_data.get("door_number"),
            street_address=user_data.get("street_address"),
            landmark=user_data.get("landmark"),
            area=user_data.get("area"),
            city=user_data.get("city"),
            state=user_data.get("state"),
            pincode=user_data.get("pincode")
        )
        
        db.add(user)
        db.commit()
        db.refresh(user)
        
        return {
            "success": True,
            "message": "User created successfully",
            "customer_id": user.customer_id
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        print(f"ERROR in create_user:\n{error_detail}")
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error creating user: {str(e)}")

@router.put("/admin/users/{customer_id}")
async def update_user(customer_id: str, user_data: dict, db: Session = Depends(get_db)):
    """Update user"""
    user = db.query(User).filter(User.customer_id == customer_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if "name" in user_data:
        user.name = user_data["name"]
    if "email" in user_data:
        user.email = user_data["email"]
    if "phone" in user_data:
        user.phone = user_data["phone"]
    if "password" in user_data:
        user.password = user_data["password"]
    if "door_number" in user_data:
        user.door_number = user_data["door_number"]
    if "street_address" in user_data:
        user.street_address = user_data["street_address"]
    if "landmark" in user_data:
        user.landmark = user_data["landmark"]
    if "area" in user_data:
        user.area = user_data["area"]
    if "city" in user_data:
        user.city = user_data["city"]
    if "state" in user_data:
        user.state = user_data["state"]
    if "pincode" in user_data:
        user.pincode = user_data["pincode"]
    
    db.commit()
    
    return {"success": True, "message": "User updated successfully"}

@router.delete("/admin/users/{customer_id}")
async def delete_user(customer_id: str, db: Session = Depends(get_db)):
    """Delete user and all related records"""
    user = db.query(User).filter(User.customer_id == customer_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get all user's accounts
    accounts = db.query(Account).filter(Account.customer_id == customer_id).all()
    account_numbers = [acc.account_number for acc in accounts]
    
    # Delete all transactions for user's accounts
    for account_number in account_numbers:
        db.query(Transaction).filter(Transaction.account_number == account_number).delete()
    
    # Delete all beneficiaries added BY this user
    db.query(Beneficiary).filter(Beneficiary.customer_id == customer_id).delete()
    
    # Delete all beneficiaries where this user's accounts are listed (added by OTHER users)
    for account_number in account_numbers:
        db.query(Beneficiary).filter(Beneficiary.beneficiary_account == account_number).delete()
    
    # Delete all user's accounts
    for account in accounts:
        db.delete(account)
    
    # Delete the user
    db.delete(user)
    db.commit()
    
    return {"success": True, "message": "User and all related records deleted successfully"}


# ============ ACCOUNT MANAGEMENT ============
@router.get("/admin/accounts")
async def list_accounts(customer_id: str = None, db: Session = Depends(get_db)):
    """List all accounts or accounts for specific user"""
    try:
        query = db.query(Account)
        if customer_id:
            query = query.filter(Account.customer_id == customer_id)
        
        accounts = query.all()
        result = []
        for a in accounts:
            # Get customer name
            try:
                user = db.query(User).filter(User.customer_id == a.customer_id).first()
                customer_name = user.name if user else None
            except:
                customer_name = None
            
            result.append({
                "account_number": a.account_number,
                "customer_id": a.customer_id,
                "account_type": a.account_type,
                "balance": float(a.balance),
                "status": a.status,
                "branch": a.branch,
                "ifsc_code": a.ifsc_code,
                "created_at": a.created_at.isoformat() if a.created_at else None,
                "customer_name": customer_name
            })
        return result
    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        print(f"ERROR in list_accounts:\n{error_detail}")
        
        # Check if it's a table doesn't exist error
        if "does not exist" in str(e) or "no such table" in str(e):
            raise HTTPException(
                status_code=500, 
                detail="Accounts table does not exist. Run: docker-compose exec backend python create_accounts_table.py"
            )
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/admin/accounts")
async def create_account(account_data: dict, db: Session = Depends(get_db)):
    """Create new account for user with initial deposit"""
    customer_id = account_data["customer_id"]
    
    # Check if user exists
    user = db.query(User).filter(User.customer_id == customer_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Generate account number
    account_number = account_data.get("account_number") or generate_account_number()
    
    # Check if account number already exists
    existing = db.query(Account).filter(Account.account_number == account_number).first()
    if existing:
        raise HTTPException(status_code=400, detail="Account number already exists")
    
    # Create account
    account = Account(
        account_number=account_number,
        customer_id=customer_id,
        account_type=account_data.get("account_type", "SAVINGS"),
        balance=Decimal("25000.00"),  # Initial deposit
        status="ACTIVE",
        branch=account_data.get("branch", "R.K.SALAI"),
        ifsc_code=account_data.get("ifsc_code", "HDFC0001097")
    )
    
    db.add(account)
    db.flush()
    
    # Create initial deposit transaction
    transaction = Transaction(
        transaction_date=datetime.utcnow(),
        description="Initial Deposit - Account Opening",
        debit_amount=Decimal("0.00"),
        credit_amount=Decimal("25000.00"),
        balance=Decimal("25000.00"),
        transaction_type="credit",
        reference_id=generate_reference_id("INIT"),
        account_number=account_number,
        status="SUCCESS"
    )
    
    db.add(transaction)
    db.commit()
    db.refresh(account)
    
    return {
        "success": True,
        "message": "Account created successfully with initial deposit of ₹25,000",
        "account_number": account.account_number,
        "balance": float(account.balance)
    }

@router.delete("/admin/accounts/{account_number}")
async def delete_account(account_number: str, db: Session = Depends(get_db)):
    """Delete account"""
    account = db.query(Account).filter(Account.account_number == account_number).first()
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    # Delete transactions
    db.query(Transaction).filter(Transaction.account_number == account_number).delete()
    
    db.delete(account)
    db.commit()
    
    return {"success": True, "message": "Account deleted successfully"}

# ============ BENEFICIARY MANAGEMENT ============
@router.get("/admin/beneficiaries")
async def list_beneficiaries(customer_id: str = None, db: Session = Depends(get_db)):
    """List beneficiaries"""
    query = db.query(Beneficiary)
    if customer_id:
        query = query.filter(Beneficiary.customer_id == customer_id)
    
    beneficiaries = query.all()
    return [{
        "id": b.id,
        "customer_id": b.customer_id,
        "beneficiary_name": b.beneficiary_name,
        "beneficiary_account": b.beneficiary_account,
        "beneficiary_ifsc": b.beneficiary_ifsc,
        "beneficiary_bank": b.beneficiary_bank,
        "nickname": b.nickname,
        "status": b.status,
        "created_at": b.created_at.isoformat() if b.created_at else None
    } for b in beneficiaries]

@router.post("/admin/beneficiaries")
async def add_beneficiary(ben_data: dict, db: Session = Depends(get_db)):
    """Add beneficiary"""
    beneficiary_id = generate_reference_id("BEN")
    
    beneficiary = Beneficiary(
        id=beneficiary_id,
        customer_id=ben_data["customer_id"],
        beneficiary_name=ben_data["beneficiary_name"],
        beneficiary_account=ben_data["beneficiary_account"],
        beneficiary_ifsc=ben_data["beneficiary_ifsc"],
        beneficiary_bank=ben_data.get("beneficiary_bank", "HDFC Bank"),
        nickname=ben_data.get("nickname"),
        status="ACTIVE"
    )
    
    db.add(beneficiary)
    db.commit()
    
    return {"success": True, "message": "Beneficiary added successfully", "id": beneficiary_id}

@router.delete("/admin/beneficiaries/{beneficiary_id}")
async def delete_beneficiary(beneficiary_id: str, db: Session = Depends(get_db)):
    """Delete beneficiary"""
    beneficiary = db.query(Beneficiary).filter(Beneficiary.id == beneficiary_id).first()
    if not beneficiary:
        raise HTTPException(status_code=404, detail="Beneficiary not found")
    
    db.delete(beneficiary)
    db.commit()
    
    return {"success": True, "message": "Beneficiary deleted successfully"}

# ============ TRANSACTION MANAGEMENT ============
@router.post("/admin/transfer")
async def create_transfer(transfer_data: dict, db: Session = Depends(get_db)):
    """Create transfer between accounts (only to beneficiaries)"""
    from_account_number = transfer_data["from_account"]
    to_account_number = transfer_data["to_account"]
    amount = Decimal(str(transfer_data["amount"]))
    narration = transfer_data.get("narration", "").strip()  # Get narration from user
    
    # Validate narration
    if not narration:
        raise HTTPException(status_code=400, detail="Narration is required for transfers")
    
    # Get from account
    from_account = db.query(Account).filter(Account.account_number == from_account_number).first()
    if not from_account:
        raise HTTPException(status_code=404, detail="Source account not found")
    
    # Check if beneficiary exists
    beneficiary = db.query(Beneficiary).filter(
        Beneficiary.customer_id == from_account.customer_id,
        Beneficiary.beneficiary_account == to_account_number,
        Beneficiary.status == "ACTIVE"
    ).first()
    
    if not beneficiary:
        raise HTTPException(status_code=400, detail="Beneficiary not found. Please add beneficiary first.")
    
    # Check balance
    if from_account.balance < amount:
        raise HTTPException(status_code=400, detail="Insufficient balance")
    
    # Get to account
    to_account = db.query(Account).filter(Account.account_number == to_account_number).first()
    if not to_account:
        raise HTTPException(status_code=404, detail="Destination account not found")
    
    # Debit from source
    from_account.balance -= amount
    debit_balance = from_account.balance
    
    debit_txn = Transaction(
        transaction_date=datetime.utcnow(),
        description=f"Transfer to {beneficiary.beneficiary_name} - {to_account_number}",
        debit_amount=amount,
        credit_amount=Decimal("0.00"),
        balance=debit_balance,
        transaction_type="debit",
        reference_id=generate_reference_id("TRF"),
        account_number=from_account_number,
        to_account=to_account_number,
        narration=narration,  # Add narration
        status="SUCCESS"
    )
    
    # Credit to destination
    to_account.balance += amount
    credit_balance = to_account.balance
    
    # Get sender name without using relationship
    sender = db.query(User).filter(User.customer_id == from_account.customer_id).first()
    sender_name = sender.name if sender else "Unknown"
    
    credit_txn = Transaction(
        transaction_date=datetime.utcnow(),
        description=f"Transfer from {sender_name} - {from_account_number}",
        debit_amount=Decimal("0.00"),
        credit_amount=amount,
        balance=credit_balance,
        transaction_type="credit",
        reference_id=debit_txn.reference_id,
        account_number=to_account_number,
        to_account=from_account_number,
        narration=narration,  # Add same narration
        status="SUCCESS"
    )
    
    db.add(debit_txn)
    db.add(credit_txn)
    db.commit()
    
    return {
        "success": True,
        "message": "Transfer completed successfully",
        "reference_id": debit_txn.reference_id,
        "from_balance": float(from_account.balance),
        "to_balance": float(to_account.balance)
    }

@router.get("/admin/transactions")
async def list_transactions(account_number: str = None, limit: int = 50, db: Session = Depends(get_db)):
    """List transactions"""
    query = db.query(Transaction)
    if account_number:
        query = query.filter(Transaction.account_number == account_number)
    
    transactions = query.order_by(Transaction.transaction_date.desc()).limit(limit).all()
    
    return [{
        "id": t.id,
        "transaction_date": t.transaction_date.isoformat() if t.transaction_date else None,
        "description": t.description,
        "debit_amount": float(t.debit_amount),
        "credit_amount": float(t.credit_amount),
        "balance": float(t.balance) if t.balance else 0,
        "transaction_type": t.transaction_type,
        "reference_id": t.reference_id,
        "account_number": t.account_number,
        "to_account": t.to_account,
        "narration": t.narration or "",  # Include narration
        "status": t.status
    } for t in transactions]

# ============ DASHBOARD STATS ============
@router.get("/admin/stats")
async def get_stats(db: Session = Depends(get_db)):
    """Get dashboard statistics"""
    total_users = db.query(User).count()
    total_accounts = db.query(Account).count()
    total_transactions = db.query(Transaction).count()
    total_balance = db.query(Account).with_entities(Account.balance).all()
    total_balance_sum = sum([float(b[0]) for b in total_balance])
    
    return {
        "total_users": total_users,
        "total_accounts": total_accounts,
        "total_transactions": total_transactions,
        "total_balance": total_balance_sum
    }
