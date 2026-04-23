#!/usr/bin/env python3
"""
Test script to verify PDF generation works correctly
"""
import sys
import os
from datetime import datetime, timedelta

# Add the app directory to the path
sys.path.append('/app')

from app.utils.pdf_generator import generate_statement_pdf

def test_pdf_generation():
    """Test PDF generation with sample data"""
    
    print("🧪 Testing PDF Generation...")
    
    # Sample account info
    account_info = {
        'name': 'JOHN DOE',
        'address_line1': '123 MAIN STREET',
        'address_line2': 'APARTMENT 4B',
        'city': 'CHENNAI',
        'pincode': '600001',
        'state': 'TAMIL NADU',
        'branch': 'R.K.SALAI',
        'email': 'john.doe@example.com',
        'customer_id': '12345678',
        'account_number': '50100123456789',
        'open_date': '01/01/2023',
    }
    
    # Sample transactions
    transactions = [
        {
            'transaction_date': datetime.now() - timedelta(days=30),
            'description': 'SALARY CREDIT',
            'reference_id': 'SAL001',
            'debit_amount': 0,
            'credit_amount': 50000,
        },
        {
            'transaction_date': datetime.now() - timedelta(days=25),
            'description': 'ATM WITHDRAWAL',
            'reference_id': 'ATM001',
            'debit_amount': 5000,
            'credit_amount': 0,
        },
        {
            'transaction_date': datetime.now() - timedelta(days=20),
            'description': 'ONLINE TRANSFER',
            'reference_id': 'TXN001',
            'debit_amount': 10000,
            'credit_amount': 0,
        },
    ]
    
    start_date = (datetime.now() - timedelta(days=31)).strftime("%d/%m/%Y")
    end_date = datetime.now().strftime("%d/%m/%Y")
    opening_balance = 25000
    
    try:
        # Generate PDF
        pdf_buffer, filename = generate_statement_pdf(
            account_info=account_info,
            transactions=transactions,
            start_date=start_date,
            end_date=end_date,
            opening_balance=opening_balance
        )
        
        # Save to local file
        os.makedirs('/app/generated_pdfs', exist_ok=True)
        local_path = f'/app/generated_pdfs/test_{filename}'
        
        with open(local_path, 'wb') as f:
            f.write(pdf_buffer.getvalue())
        
        print(f"✅ PDF generated successfully!")
        print(f"📄 Filename: {filename}")
        print(f"💾 Saved to: {local_path}")
        print(f"📊 Transactions: {len(transactions)}")
        print(f"💰 Opening Balance: ₹{opening_balance:,.2f}")
        print(f"🔒 PDF Password: {account_info['customer_id']} (Customer ID)")
        
        return True
        
    except Exception as e:
        print(f"❌ Error generating PDF: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_pdf_generation()
    if success:
        print("\n🎉 PDF generation test completed successfully!")
    else:
        print("\n💥 PDF generation test failed!")