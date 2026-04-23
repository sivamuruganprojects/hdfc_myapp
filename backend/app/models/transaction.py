"""Transaction model"""

from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, Numeric, String, Text, ForeignKey

from app.database import Base


class Transaction(Base):
    """Represents a single account transaction with proper accounting logic."""

    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    transaction_date = Column(DateTime, nullable=False, default=datetime.utcnow, index=True)
    description = Column(Text, nullable=False)
    debit_amount = Column(Numeric(15, 2), nullable=False, default=0)
    credit_amount = Column(Numeric(15, 2), nullable=False, default=0)
    balance = Column(Numeric(15, 2), default=0.00)  # Running balance
    transaction_type = Column(String(20), nullable=True)  # debit, credit, transfer
    reference_id = Column(String(100), nullable=True, index=True)
    account_number = Column(String(50), ForeignKey('accounts.account_number'), index=True, nullable=True)
    to_account = Column(String(50), nullable=True)  # For transfers
    status = Column(String(20), default="SUCCESS")  # SUCCESS, PENDING, FAILED
    narration = Column(String(500), nullable=True)  # User-provided narration/note
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
