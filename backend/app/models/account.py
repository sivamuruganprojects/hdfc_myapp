"""Account Model"""
from sqlalchemy import Column, String, Numeric, DateTime, ForeignKey
from datetime import datetime
from app.database import Base

class Account(Base):
    __tablename__ = "accounts"
    
    account_number = Column(String(50), primary_key=True, index=True)
    customer_id = Column(String(50), ForeignKey('users.customer_id'), nullable=False)
    account_type = Column(String(50), default="SAVINGS")  # SAVINGS, CURRENT
    balance = Column(Numeric(15, 2), default=0.00)
    status = Column(String(20), default="ACTIVE")  # ACTIVE, INACTIVE, CLOSED
    branch = Column(String(100), default="R.K.SALAI")
    ifsc_code = Column(String(20), default="HDFC0001097")
    created_at = Column(DateTime, default=datetime.utcnow)
