"""Beneficiary Model"""
from sqlalchemy import Column, String, DateTime, ForeignKey
from datetime import datetime
from app.database import Base

class Beneficiary(Base):
    __tablename__ = "beneficiaries"
    
    id = Column(String(50), primary_key=True, index=True)
    customer_id = Column(String(50), ForeignKey('users.customer_id'), nullable=False)
    beneficiary_name = Column(String(100), nullable=False)
    beneficiary_account = Column(String(50), nullable=False)
    beneficiary_ifsc = Column(String(20), nullable=False)
    beneficiary_bank = Column(String(100))
    nickname = Column(String(50))
    status = Column(String(20), default="ACTIVE")  # ACTIVE, INACTIVE
    created_at = Column(DateTime, default=datetime.utcnow)
