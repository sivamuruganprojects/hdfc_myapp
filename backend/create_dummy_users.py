"""Create dummy users with password 'test'"""
from sqlalchemy import text
from app.database import SessionLocal
from app.models.user import User
import random
import string

def generate_customer_id():
    """Generate random 9-digit customer ID"""
    return ''.join(random.choices(string.digits, k=9))

def create_dummy_users():
    """Create dummy users with password 'test'"""
    db = SessionLocal()
    
    try:
        print("Creating dummy users...")
        print("="*80)
        
        # Check if users already exist
        result = db.execute(text("SELECT COUNT(*) FROM users"))
        existing_count = result.fetchone()[0]
        
        if existing_count > 0:
            print(f"⚠️  Warning: {existing_count} user(s) already exist in database")
            print("   Continuing to add new users...\n")
        
        # Dummy user data
        users_data = [
            {
                "name": "John Doe",
                "email": "john.doe@example.com",
                "phone": "9876543210",
                "door_number": "123",
                "street_address": "Main Street",
                "landmark": "Near City Mall",
                "area": "Downtown",
                "city": "Mumbai",
                "state": "Maharashtra",
                "pincode": "400001"
            },
            {
                "name": "Jane Smith",
                "email": "jane.smith@example.com",
                "phone": "9876543211",
                "door_number": "456",
                "street_address": "Park Avenue",
                "landmark": "Opposite Park",
                "area": "Central",
                "city": "Delhi",
                "state": "Delhi",
                "pincode": "110001"
            },
            {
                "name": "Robert Johnson",
                "email": "robert.j@example.com",
                "phone": "9876543212",
                "door_number": "789",
                "street_address": "Lake Road",
                "landmark": "Near Lake",
                "area": "Lakeside",
                "city": "Bangalore",
                "state": "Karnataka",
                "pincode": "560001"
            },
            {
                "name": "Emily Davis",
                "email": "emily.davis@example.com",
                "phone": "9876543213",
                "door_number": "321",
                "street_address": "Hill View",
                "landmark": "Near Temple",
                "area": "Hillside",
                "city": "Chennai",
                "state": "Tamil Nadu",
                "pincode": "600001"
            },
            {
                "name": "Michael Brown",
                "email": "michael.b@example.com",
                "phone": "9876543214",
                "door_number": "654",
                "street_address": "Beach Road",
                "landmark": "Near Beach",
                "area": "Coastal",
                "city": "Goa",
                "state": "Goa",
                "pincode": "403001"
            }
        ]
        
        created_users = []
        
        for user_data in users_data:
            # Generate unique customer ID
            customer_id = generate_customer_id()
            
            # Check if customer ID already exists (very unlikely but safe)
            while db.query(User).filter(User.customer_id == customer_id).first():
                customer_id = generate_customer_id()
            
            # Create user
            user = User(
                customer_id=customer_id,
                password="test",  # All users have password "test"
                name=user_data["name"],
                email=user_data["email"],
                phone=user_data["phone"],
                door_number=user_data["door_number"],
                street_address=user_data["street_address"],
                landmark=user_data["landmark"],
                area=user_data["area"],
                city=user_data["city"],
                state=user_data["state"],
                pincode=user_data["pincode"]
            )
            
            db.add(user)
            created_users.append({
                "customer_id": customer_id,
                "name": user_data["name"],
                "email": user_data["email"],
                "city": user_data["city"]
            })
        
        db.commit()
        
        print(f"✅ Successfully created {len(created_users)} user(s)")
        print("="*80)
        print("\n📋 User Credentials (Password: test for all):")
        print("="*80)
        
        for user in created_users:
            print(f"\n👤 {user['name']}")
            print(f"   Customer ID: {user['customer_id']}")
            print(f"   Password:    test")
            print(f"   Email:       {user['email']}")
            print(f"   City:        {user['city']}")
            print("-"*80)
        
        print("\n" + "="*80)
        print("📝 Quick Login Reference:")
        print("="*80)
        for user in created_users:
            print(f"Customer ID: {user['customer_id']:12} | Password: test | Name: {user['name']}")
        
        print("\n" + "="*80)
        print("🔗 Login URL: http://127.0.0.1:8000/login2")
        print("="*80)
        
        print("\n💡 Next Steps:")
        print("   1. Login with any customer ID and password 'test'")
        print("   2. Create accounts via admin panel: http://127.0.0.1:8000/admin-accounts")
        print("   3. Make transfers between accounts")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_dummy_users()
