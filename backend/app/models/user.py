"""User Model"""
from sqlalchemy import Column, String, DateTime, Date
from datetime import datetime
from app.database import Base

class User(Base):
    __tablename__ = "users"

    customer_id = Column(String(50), primary_key=True, index=True)
    password = Column(String(255), nullable=False)
    name = Column(String(100), nullable=False)
    email = Column(String(100))
    phone = Column(String(20))
    date_of_birth = Column(Date, nullable=True)

    # Address fields
    door_number = Column(String(50))
    street_address = Column(String(200))
    landmark = Column(String(100))
    area = Column(String(100))
    city = Column(String(100))
    state = Column(String(100))
    pincode = Column(String(10))

    created_at = Column(DateTime, default=datetime.utcnow)
