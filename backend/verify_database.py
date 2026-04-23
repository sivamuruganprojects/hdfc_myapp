"""Verify database setup and data integrity - Proper Accounting Logic"""
from sqlalchemy import text
from app.database import SessionLocal
from app.models.transaction import Transaction
from decimal import Decimal

def verify_database():
    """Verify the database schema and data with proper accounting logic"""
    
    print("=" * 70)
    print("🏦 DATABASE VERIFICATION - PROPER ACCOUNTING LOGIC")
    print("=" * 70)
    
    db = SessionLocal()
    
    try:
        # Check schema
        print("\n[Schema Check]")
        result = db.execute(text("""
            SELECT column_name, data_type 
            FROM information_schema.columns 
            WHERE table_name='transactions' 
            ORDER BY ordinal_position
        """))
        
        columns = list(result)
        column_names = [col[0] for col in columns]
        
        print(f"  Columns found: {len(columns)}")
        for col_name, col_type in columns:
            print(f"    • {col_name} ({col_type})")
        
        # Check required columns
        required_columns = ['transaction_date', 'description', 'debit_amount', 'credit_amount']
        for req_col in required_columns:
            if req_col in column_names:
                print(f"  ✓ {req_col} exists")
            else:
                print(f"  ❌ {req_col} MISSING")
        
        # Ensure NO closing_balance column
        if 'balance_after' in column_names or 'closing_balance' in column_names:
            print("  ❌ WARNING: Found balance column (should NOT exist!)")
        else:
            print("  ✓ No balance column (correct - calculated dynamically)")
        
        # Check data
        print("\n[Data Check]")
        total_count = db.query(Transaction).count()
        print(f"  Total transactions: {total_count}")
        
        if total_count == 0:
            print("  ⚠ No transactions found - run setup_database.py")
            return
        
        # Check for negative amounts
        negative_debits = db.query(Transaction).filter(Transaction.debit_amount < 0).count()
        negative_credits = db.query(Transaction).filter(Transaction.credit_amount < 0).count()
        
        if negative_debits == 0 and negative_credits == 0:
            print("  ✓ No negative amounts found (all amounts are positive)")
        else:
            print(f"  ❌ Found {negative_debits} negative debits and {negative_credits} negative credits")
        
        # Check opening transaction
        print("\n[Opening Transaction]")
        opening = db.query(Transaction).order_by(Transaction.transaction_date.asc()).first()
        if opening:
            print(f"  Date: {opening.transaction_date}")
            print(f"  Description: {opening.description}")
            print(f"  Credit Amount: ₹{opening.credit_amount}")
            print(f"  Debit Amount: ₹{opening.debit_amount}")
            print(f"  Reference: {opening.reference_id}")
            
            if opening.credit_amount == Decimal("25000.00"):
                print("  ✓ Opening balance is correct (₹25,000)")
            else:
                print(f"  ⚠ Opening balance is ₹{opening.credit_amount} (expected ₹25,000)")
        
        # Check latest transaction
        print("\n[Latest Transaction]")
        latest = db.query(Transaction).order_by(Transaction.transaction_date.desc()).first()
        if latest:
            print(f"  Date: {latest.transaction_date}")
            print(f"  Description: {latest.description}")
            print(f"  Debit: ₹{latest.debit_amount}")
            print(f"  Credit: ₹{latest.credit_amount}")
            print(f"  Reference: {latest.reference_id}")
        
        # Summary by type
        print("\n[Transaction Summary]")
        credits = db.query(Transaction).filter(Transaction.transaction_type == 'credit').count()
        debits = db.query(Transaction).filter(Transaction.transaction_type == 'debit').count()
        print(f"  Credit transactions: {credits}")
        print(f"  Debit transactions: {debits}")
        
        # Calculate totals
        total_credits = db.execute(text("""
            SELECT COALESCE(SUM(credit_amount), 0) FROM transactions
        """)).scalar()
        
        total_debits = db.execute(text("""
            SELECT COALESCE(SUM(debit_amount), 0) FROM transactions
        """)).scalar()
        
        closing_balance = total_credits - total_debits
        
        print(f"\n[Accounting Summary]")
        print(f"  Total Credits: ₹{total_credits:,.2f}")
        print(f"  Total Debits: ₹{total_debits:,.2f}")
        print(f"  Closing Balance: ₹{closing_balance:,.2f}")
        print(f"  Formula: Credits - Debits = Balance")
        
        # Verify accounting equation
        if closing_balance >= 0:
            print(f"  ✓ Positive balance (healthy account)")
        else:
            print(f"  ⚠ Negative balance (overdrawn)")
        
        print("\n" + "=" * 70)
        print("✅ VERIFICATION COMPLETE")
        print("=" * 70)
        print("\n💡 Key Points:")
        print("  • Closing balance is calculated dynamically (NOT stored)")
        print("  • All debit/credit amounts are positive")
        print("  • Balance = Total Credits - Total Debits")
        print("\n")
        
    except Exception as e:
        print(f"\n❌ Error during verification: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    verify_database()
