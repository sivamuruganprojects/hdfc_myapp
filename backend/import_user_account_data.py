#!/usr/bin/env python3
"""
Script to import Jothimalar's data from updated Excel file into database
"""
import pandas as pd
import os
import sys
from datetime import datetime
from decimal import Decimal

# Add the app directory to the path
sys.path.append('/app')

from app.database import SessionLocal, engine
from app.models import User, Account, Transaction
from sqlalchemy.orm import Session

# Simple password hashing for now
import hashlib

def hash_password(password: str) -> str:
    # Simple SHA256 hash for now
    return hashlib.sha256(password.encode()).hexdigest()

def import_jothimalar_data():
    """Import User's data from Excel file"""
    
    excel_file = "user_account_and_transactions_data.xlsx"
    
    if not os.path.exists(excel_file):
        print(f"❌ Error: {excel_file} not found!")
        return False
    
    try:
        # Read Excel sheets
        excel_data = pd.read_excel(excel_file, sheet_name=None)
        
        # Extract user data
        user_data = excel_data['User & Account Details']
        user_info = dict(zip(user_data['Field'], user_data['Value']))
        
        # Extract transactions
        transactions_data = excel_data['Transactions']
        
        print("📋 Excel columns found:")
        for col in transactions_data.columns:
            print(f"  - '{col}'")
        print()
        
        print("=" * 60)
        print("IMPORTING USER'S DATA")
        print("=" * 60)
        
        # Create database session
        db = SessionLocal()
        
        try:
            # 1. Create or update user
            customer_id = str(user_info['Customer ID'])
            existing_user = db.query(User).filter(User.customer_id == customer_id).first()
            
            if existing_user:
                print(f"👤 Updating existing user: {customer_id}")
                # Update user details
                existing_user.name = user_info['Name']
                existing_user.email = user_info['Email']
                existing_user.phone = str(user_info['Phone'])
                existing_user.password = hash_password(user_info['Password'])
                existing_user.door_number = str(user_info['Door Number'])
                existing_user.street_address = user_info['Street Address']
                existing_user.landmark = user_info['Landmark']
                existing_user.area = user_info['Area']
                existing_user.city = user_info['City']
                existing_user.state = user_info['State']
                existing_user.pincode = str(user_info['Pincode'])
                user = existing_user
            else:
                print(f"👤 Creating new user: {customer_id}")
                user = User(
                    customer_id=customer_id,
                    name=user_info['Name'],
                    email=user_info['Email'],
                    phone=str(user_info['Phone']),
                    password=hash_password(user_info['Password']),
                    door_number=str(user_info['Door Number']),
                    street_address=user_info['Street Address'],
                    landmark=user_info['Landmark'],
                    area=user_info['Area'],
                    city=user_info['City'],
                    state=user_info['State'],
                    pincode=str(user_info['Pincode']),
                    created_at=datetime.now()
                )
                db.add(user)
            
            db.commit()
            print(f"✅ User saved: {user.name} ({user.customer_id})")
            
            # 2. Create or update account
            account_number = str(user_info['Account Number'])
            existing_account = db.query(Account).filter(Account.account_number == account_number).first()
            
            if existing_account:
                print(f"🏦 Updating existing account: {account_number}")
                existing_account.customer_id = customer_id
                existing_account.account_type = user_info['Account Type']
                existing_account.branch = user_info['Branch']
                existing_account.ifsc_code = user_info['IFSC Code']
                existing_account.status = 'ACTIVE'
                account = existing_account
            else:
                print(f"🏦 Creating new account: {account_number}")
                account = Account(
                    account_number=account_number,
                    customer_id=customer_id,
                    account_type=user_info['Account Type'],
                    balance=Decimal('0.00'),  # Will be updated with transactions
                    status='ACTIVE',
                    branch=user_info['Branch'],
                    ifsc_code=user_info['IFSC Code'],
                    created_at=datetime.now()
                )
                db.add(account)
            
            db.commit()
            print(f"✅ Account saved: {account.account_number}")
            
            # 3. Clear existing transactions for this account
            existing_transactions = db.query(Transaction).filter(Transaction.account_number == account_number).count()
            if existing_transactions > 0:
                print(f"🗑️ Clearing {existing_transactions} existing transactions...")
                db.query(Transaction).filter(Transaction.account_number == account_number).delete()
                db.commit()
            
            # 4. Import transactions
            print(f"💳 Importing {len(transactions_data)} transactions...")
            
            # CRITICAL FIX: Sort transactions by serial number to preserve Excel order
            print("🔄 Sorting transactions by serial number to preserve Excel order...")
            transactions_data = transactions_data.sort_values('#', ascending=True)
            print(f"✅ Transactions sorted by serial number (#{transactions_data['#'].min()} to #{transactions_data['#'].max()})")
            
            for index, row in transactions_data.iterrows():
                # Get serial number from Excel
                serial_number = int(row['#'])
                
                # Parse date - handle multiple date formats
                date_str = str(row['Date']).strip()
                try:
                    # Try DD-MMM-YYYY format first (e.g., "01-Apr-2021")
                    transaction_date = datetime.strptime(date_str, '%d-%b-%Y')
                except ValueError:
                    try:
                        # Try DD/MM/YY format (e.g., "01/04/21")
                        transaction_date = datetime.strptime(date_str, '%d/%m/%y')
                    except ValueError:
                        try:
                            # Try DD/MM/YYYY format (e.g., "01/04/2021")
                            transaction_date = datetime.strptime(date_str, '%d/%m/%Y')
                        except ValueError:
                            try:
                                # Try DD-MM-YYYY format (e.g., "01-04-2021")
                                transaction_date = datetime.strptime(date_str, '%d-%m-%Y')
                            except ValueError:
                                try:
                                    # Try YYYY-MM-DD HH:MM:SS format (e.g., "2021-08-04 00:00:00")
                                    transaction_date = datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S')
                                except ValueError:
                                    try:
                                        # Try YYYY-MM-DD format (e.g., "2021-08-04")
                                        transaction_date = datetime.strptime(date_str, '%Y-%m-%d')
                                    except ValueError:
                                        print(f"❌ Could not parse date: {date_str} at serial #{serial_number}")
                                        continue
                
                # Handle NaN values - using correct column names from current Excel format
                debit_amount = Decimal(str(row['Debit (₹)'])) if pd.notna(row['Debit (₹)']) and str(row['Debit (₹)']).strip() != '' else Decimal('0.00')
                credit_amount = Decimal(str(row['Credit (₹)'])) if pd.notna(row['Credit (₹)']) and str(row['Credit (₹)']).strip() != '' else Decimal('0.00')
                balance = Decimal(str(row['Balance (₹)']))
                narration = str(row['Narration']) if pd.notna(row['Narration']) else None
                
                transaction = Transaction(
                    transaction_date=transaction_date,
                    description=narration or 'Transaction',  # Use narration as description
                    debit_amount=debit_amount,
                    credit_amount=credit_amount,
                    balance=balance,
                    transaction_type=row['Type'] if pd.notna(row['Type']) else 'DEBIT' if debit_amount > 0 else 'CREDIT',
                    reference_id=str(row['Reference ID']) if pd.notna(row['Reference ID']) else None,
                    account_number=account_number,
                    status='COMPLETED',  # Default status
                    narration=narration,
                    # Use serial number to ensure microsecond-level ordering
                    created_at=datetime.now().replace(microsecond=serial_number)
                )
                db.add(transaction)
                
                # Show progress with serial number for verification
                if serial_number % 100 == 0:
                    db.commit()
                    print(f"  ✅ Imported {serial_number} transactions (up to serial #{serial_number})...")
            
            # Final commit
            db.commit()
            
            # Update account balance to final balance
            final_balance = Decimal(str(transactions_data.iloc[-1]['Balance (₹)']))
            account.balance = final_balance
            db.commit()
            
            print(f"✅ All transactions imported successfully!")
            print(f"💰 Final account balance: ₹{final_balance:,.2f}")
            
            # Verify data order by checking transactions on the same date
            print("\n🔍 Verifying transaction order...")
            sample_date_query = db.query(Transaction).filter(
                Transaction.account_number == account_number,
                Transaction.transaction_date == transactions_data.iloc[0]['Date']  # Check first date
            ).order_by(Transaction.created_at).limit(5)
            
            sample_transactions = sample_date_query.all()
            if len(sample_transactions) > 1:
                print(f"📅 Sample transactions for {transactions_data.iloc[0]['Date']}:")
                for i, txn in enumerate(sample_transactions):
                    print(f"  {i+1}. ₹{txn.debit_amount if txn.debit_amount > 0 else txn.credit_amount} - {txn.narration[:50]}...")
            
            # Verify data
            user_count = db.query(User).count()
            account_count = db.query(Account).count()
            transaction_count = db.query(Transaction).filter(Transaction.account_number == account_number).count()
            
            print("\n📊 DATABASE SUMMARY:")
            print(f"👥 Total Users: {user_count}")
            print(f"🏦 Total Accounts: {account_count}")
            print(f"💳 Total Transactions: {transaction_count}")
            print(f"🔢 Serial Number Range: #{transactions_data['#'].min()} to #{transactions_data['#'].max()}")
            
            return True
            
        except Exception as e:
            db.rollback()
            print(f"❌ Database error: {e}")
            return False
        finally:
            db.close()
            
    except Exception as e:
        print(f"❌ Error reading Excel file: {e}")
        return False

if __name__ == "__main__":
    success = import_jothimalar_data()
    if success:
        print("\n🎉 Data import completed successfully!")
    else:
        print("\n💥 Data import failed!")