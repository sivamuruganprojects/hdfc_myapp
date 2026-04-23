"""Seed users table with test data"""
from app.database import SessionLocal, engine, Base
from app.models.user import User

def seed_users():
    """Create test users"""
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        # Clear existing users
        print("Clearing existing users...")
        db.query(User).delete()
        db.commit()
        
        print("Creating test users...")
        
        users = [
            User(
                customer_id="251850705",
                password="password123",
                name="Jothimalar",
                email="jothimalar1227@gmail.com"
            ),
            User(
                customer_id="12345678",
                password="test123",
                name="Test User",
                email="test@example.com"
            ),
            User(
                customer_id="2516373783",
                password="demo123",
                name="Demo User",
                email="demo@example.com"
            ),
        ]
        
        db.add_all(users)
        db.commit()
        
        print(f"✓ Created {len(users)} test users")
        print("\nTest Credentials:")
        for user in users:
            print(f"  Customer ID: {user.customer_id} | Password: {user.password}")
        
    except Exception as e:
        print(f"Error seeding users: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_users()
