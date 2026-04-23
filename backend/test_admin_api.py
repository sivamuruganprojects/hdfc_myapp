"""Test Admin API Endpoints"""
import requests
import json

BASE_URL = "http://127.0.0.1:8000/api"

def test_admin_login():
    """Test admin login"""
    print("\n1. Testing Admin Login...")
    response = requests.post(f"{BASE_URL}/admin/login", json={
        "username": "admin",
        "password": "admin123"
    })
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    return response.status_code == 200

def test_create_user():
    """Test user creation"""
    print("\n2. Testing User Creation...")
    response = requests.post(f"{BASE_URL}/admin/users", json={
        "name": "Test User",
        "email": "test@example.com",
        "phone": "9876543210",
        "address": "123 Test Street",
        "password": "test123"
    })
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Response: {data}")
    return data.get("customer_id") if response.status_code == 200 else None

def test_create_account(customer_id):
    """Test account creation"""
    print(f"\n3. Testing Account Creation for {customer_id}...")
    response = requests.post(f"{BASE_URL}/admin/accounts", json={
        "customer_id": customer_id,
        "account_type": "SAVINGS"
    })
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Response: {data}")
    return data.get("account_number") if response.status_code == 200 else None

def test_list_users():
    """Test listing users"""
    print("\n4. Testing List Users...")
    response = requests.get(f"{BASE_URL}/admin/users")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Total Users: {len(data)}")
    if data:
        print(f"First User: {data[0]}")
    return response.status_code == 200

def test_list_accounts(customer_id):
    """Test listing accounts"""
    print(f"\n5. Testing List Accounts for {customer_id}...")
    response = requests.get(f"{BASE_URL}/admin/accounts", params={"customer_id": customer_id})
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Total Accounts: {len(data)}")
    if data:
        print(f"Account: {data[0]}")
    return response.status_code == 200

def test_get_stats():
    """Test dashboard stats"""
    print("\n6. Testing Dashboard Stats...")
    response = requests.get(f"{BASE_URL}/admin/stats")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Stats: {json.dumps(data, indent=2)}")
    return response.status_code == 200

def run_all_tests():
    """Run all tests"""
    print("=" * 50)
    print("HDFC Admin API Test Suite")
    print("=" * 50)
    
    try:
        # Test 1: Admin Login
        if not test_admin_login():
            print("\n❌ Admin login failed!")
            return
        
        # Test 2: Create User
        customer_id = test_create_user()
        if not customer_id:
            print("\n❌ User creation failed!")
            return
        
        # Test 3: Create Account
        account_number = test_create_account(customer_id)
        if not account_number:
            print("\n❌ Account creation failed!")
            return
        
        # Test 4: List Users
        if not test_list_users():
            print("\n❌ List users failed!")
            return
        
        # Test 5: List Accounts
        if not test_list_accounts(customer_id):
            print("\n❌ List accounts failed!")
            return
        
        # Test 6: Get Stats
        if not test_get_stats():
            print("\n❌ Get stats failed!")
            return
        
        print("\n" + "=" * 50)
        print("✅ All tests passed successfully!")
        print("=" * 50)
        print(f"\nTest User Created:")
        print(f"  Customer ID: {customer_id}")
        print(f"  Account Number: {account_number}")
        print(f"  Initial Balance: ₹25,000")
        print(f"  Password: test123")
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Cannot connect to backend server!")
        print("Make sure the server is running: uvicorn app.main:app --reload")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")

if __name__ == "__main__":
    run_all_tests()
