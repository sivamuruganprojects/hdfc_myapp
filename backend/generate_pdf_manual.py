#!/usr/bin/env python3
"""
Manual PDF generation script - generates PDF for any user
"""
import sys
import os
from datetime import datetime, timedelta

# Add the app directory to the path
sys.path.append('/app')

from app.database import SessionLocal
from app.models.user import User
from app.models.account import Account
from app.models.transaction import Transaction
from app.utils.pdf_generator import generate_statement_pdf
from sqlalchemy import func

def generate_pdf_for_user(customer_id=None):
    """Generate PDF for a specific user"""
    
    db = SessionLocal()
    
    try:
        # If no customer_id provided, list all users
        if not customer_id:
            print("📋 Available users:")
            users = db.query(User).all()
            for user in users:
                print(f"  - Customer ID: {user.customer_id} | Name: {user.name}")
            print("\nUsage: python generate_pdf_manual.py <customer_id>")
            return False
        
        # Get user
        user = db.query(User).filter(User.customer_id == customer_id).first()
        if not user:
            print(f"❌ User with Customer ID {customer_id} not found!")
            return False
        
        # Get account
        account = db.query(Account).filter(Account.customer_id == customer_id).first()
        if not account:
            print(f"❌ No account found for Customer ID {customer_id}!")
            return False
        
        print(f"👤 Generating PDF for: {user.name} ({customer_id})")
        print(f"🏦 Account: {account.account_number}")
        
        # Date range - last 6 months
        end_date = datetime.now()
        start_date = end_date - timedelta(days=180)
        
        # Get transactions
        transactions_query = db.query(Transaction).filter(
            Transaction.account_number == account.account_number,
            Transaction.transaction_date >= start_date,
            Transaction.transaction_date <= end_date
        ).order_by(Transaction.transaction_date.asc()).all()
        
        print(f"📊 Found {len(transactions_query)} transactions")
        
        # Convert to format expected by PDF generator
        transactions_list = []
        for tx in transactions_query:
            transactions_list.append({
                'transaction_date': tx.transaction_date,
                'description': tx.description,
                'reference_id': tx.reference_id or '',
                'debit_amount': float(tx.debit_amount or 0),
                'credit_amount': float(tx.credit_amount or 0),
            })
        
        # Calculate opening balance
        opening_result = db.query(
            func.coalesce(func.sum(Transaction.credit_amount), 0).label('total_credits'),
            func.coalesce(func.sum(Transaction.debit_amount), 0).label('total_debits')
        ).filter(
            Transaction.account_number == account.account_number,
            Transaction.transaction_date < start_date
        ).first()
        
        opening_credits = float(opening_result.total_credits) if opening_result else 0.0
        opening_debits = float(opening_result.total_debits) if opening_result else 0.0
        opening_balance = opening_credits - opening_debits
        
        # Build account info
        address_line1 = f"{user.door_number or ''} {user.street_address or ''}".strip() or 'Address Line 1'
        address_line2 = f"{user.landmark or ''} {user.area or ''}".strip() or 'Address Line 2'
        
        account_info = {
            'name': user.name.upper(),
            'address_line1': address_line1,
            'address_line2': address_line2,
            'city': user.city or 'City',
            'pincode': user.pincode or '000000',
            'state': user.state or 'State',
            'branch': 'R.K.SALAI',
            'email': user.email or 'email@example.com',
            'customer_id': user.customer_id,
            'account_number': account.account_number,
            'open_date': account.created_at.strftime("%d/%m/%Y") if account.created_at else '01/01/2023',
        }
        
        # Generate PDF
        start_date_str = start_date.strftime("%d/%m/%Y")
        end_date_str = end_date.strftime("%d/%m/%Y")
        
        pdf_buffer, filename = generate_statement_pdf(
            account_info=account_info,
            transactions=transactions_list,
            start_date=start_date_str,
            end_date=end_date_str,
            opening_balance=opening_balance
        )
        
        # Save to local file
        os.makedirs('/app/generated_pdfs', exist_ok=True)
        local_path = f'/app/generated_pdfs/{filename}'
        
        with open(local_path, 'wb') as f:
            f.write(pdf_buffer.getvalue())
        
        print(f"✅ PDF generated successfully!")
        print(f"📄 Filename: {filename}")
        print(f"💾 Saved to: {local_path}")
        print(f"📅 Period: {start_date_str} to {end_date_str}")
        print(f"💰 Opening Balance: ₹{opening_balance:,.2f}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()

if __name__ == "__main__":
    customer_id = sys.argv[1] if len(sys.argv) > 1 else None
    success = generate_pdf_for_user(customer_id)
    
    if success:
        print("\n🎉 PDF generation completed successfully!")
    else:
        print("\n💥 PDF generation failed!")