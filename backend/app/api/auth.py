"""Authentication API"""
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.user import User
import hashlib

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def hash_password(password: str) -> str:
    """Hash password using SHA256"""
    return hashlib.sha256(password.encode()).hexdigest()

@router.post("/validate-customer")
async def validate_customer(credentials: dict, db: Session = Depends(get_db)):
    """Validate if customer ID exists"""
    customer_id = credentials.get("customer_id", "").strip()
    
    # Validate empty field
    if not customer_id:
        raise HTTPException(status_code=400, detail="Customer ID is required")
    
    # Check if user exists
    user = db.query(User).filter(User.customer_id == customer_id).first()
    
    if not user:
        return {
            "valid": False,
            "message": "Customer ID not found. Please check and try again."
        }
    
    return {
        "valid": True,
        "message": "Customer ID found",
        "customer_name": user.name
    }

@router.post("/login")
async def login(credentials: dict, db: Session = Depends(get_db)):
    """Validate customer ID and password"""
    customer_id = credentials.get("customer_id", "").strip()
    password = credentials.get("password", "").strip()
    
    # Validate empty fields
    if not customer_id or not password:
        raise HTTPException(status_code=400, detail="Customer ID and Password are required")
    
    # Check if user exists
    user = db.query(User).filter(User.customer_id == customer_id).first()
    
    if not user:
        raise HTTPException(status_code=401, detail="Customer ID/IPIN (Password) is invalid. Please try again.")
    
    # Verify password using hash
    hashed_password = hash_password(password)
    if user.password != hashed_password:
        raise HTTPException(status_code=401, detail="Customer ID/IPIN (Password) is invalid. Please try again.")
    
    return {
        "success": True,
        "message": "Login successful",
        "customer_id": user.customer_id,
        "name": user.name
    }

@router.post("/register")
async def register(user_data: dict):
    return {"message": "User registered", "user_id": "123"}

