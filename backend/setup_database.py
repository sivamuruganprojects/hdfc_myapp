"""Complete database setup script - Proper Accounting Logic"""
from sqlalchemy import text
from app.database import engine, SessionLocal, Base
from app.models.transaction import Transaction
from datetime import datetime, timedelta
from decimal import Decimal

def setup_database():
    """Complete database setup with proper accounting logic"""
    
    print("=" * 70)
    print("🏦 BANKING TRANSACTIONS SYSTEM - PROPER ACCOUNTING SETUP")
    print("=" * 70)
    
    # Step 1: Drop and recreate tables for clean slate
    print("\n[1/4] Creating fresh database schema...")
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    print("✓ Tables created with proper schema")
    print("  • NO closing_balance column (calculated in UI)")
    print("  • Proper debit_amount and credit_amount columns")
    
    db = SessionLocal()
    
    try:
        # Step 2: Verify schema
        print("\n[2/4] Verifying schema...")
        result = db.execute(text("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name='transactions' 
            ORDER BY ordinal_position
        """))
        columns = [row[0] for row in result]
        print(f"  Columns: {', '.join(columns)}")
        
        # Ensure no closing_balance column
        if 'balance_after' in columns or 'closing_balance' in columns:
            print("  ⚠ WARNING: Found balance column, removing...")
            if 'balance_after' in columns:
                db.execute(text("ALTER TABLE transactions DROP COLUMN balance_after"))
            if 'closing_balance' in columns:
                db.execute(text("ALTER TABLE transactions DROP COLUMN closing_balance"))
            db.commit()
            print("  ✓ Removed balance columns")
        else:
            print("  ✓ No balance columns (correct!)")
        
        # Step 3: Clear any existing data
        print("\n[3/4] Clearing existing data...")
        count = db.query(Transaction).count()
        if count > 0:
            db.query(Transaction).delete()
            db.commit()
            print(f"  ✓ Deleted {count} old transactions")
        else:
            print("  ✓ No existing data to clear")
        
        # Step 4: Seed with proper accounting data
        print("\n[4/4] Seeding with proper accounting data...")
        
        base_date = datetime.utcnow()
        transactions = []
        
        # Opening Balance - ₹25,000 CREDIT
        transactions.append(
            Transaction(
                transaction_date=base_date - timedelta(days=30),
                description="Opening Balance",
                debit_amount=Decimal("0.00"),
                credit_amount=Decimal("25000.00"),
                transaction_type="credit",
                reference_id="OB001",
                account_number="1234567890",
                created_at=base_date - timedelta(days=30)
            )
        )
        
        # Realistic transactions with proper accounting
        transaction_data = [
            # (days_ago, description, debit, credit, ref_id)
            (28, "Salary Credit - January 2024", 0, 45000, "SAL202401"),
            (27, "ATM Withdrawal - Main Street Branch", 5000, 0, "ATM20240127001"),
            (26, "Online Transfer to John Doe", 8000, 0, "TRF20240126001"),
            (25, "Electricity Bill Payment - BESCOM", 1250, 0, "BILL20240125001"),
            (24, "Mobile Recharge - Airtel", 599, 0, "RECH20240124001"),
            (23, "Amazon Purchase - Electronics", 12499, 0, "AMZ20240123001"),
            (22, "Refund - Product Return", 0, 2500, "REF20240122001"),
            (21, "Restaurant - The Grand Hotel", 3200, 0, "POS20240121001"),
            (20, "Uber Ride Payment", 450, 0, "UBER20240120001"),
            (19, "Freelance Income - Web Development", 0, 15000, "FRE20240119001"),
            (18, "Grocery Shopping - BigBasket", 4500, 0, "BB20240118001"),
            (17, "Netflix Subscription", 649, 0, "SUB20240117001"),
            (16, "Rent Payment - February 2024", 18000, 0, "RENT202402"),
            (15, "Interest Credit - Savings Account", 0, 125, "INT20240115001"),
            (14, "Insurance Premium - LIC", 5000, 0, "INS20240114001"),
            (13, "Swiggy Food Order", 850, 0, "SWG20240113001"),
            (12, "Dividend Credit - Mutual Funds", 0, 3500, "DIV20240112001"),
            (11, "Petrol - Indian Oil", 2500, 0, "FUEL20240111001"),
            (10, "Medical Store - Apollo Pharmacy", 1200, 0, "MED20240110001"),
            (9, "Cashback Credit - Credit Card", 0, 500, "CB20240109001"),
            (8, "Online Course - Udemy", 1299, 0, "EDU20240108001"),
            (7, "Zomato Food Delivery", 650, 0, "ZOM20240107001"),
            (6, "Bonus Credit - Performance Bonus", 0, 10000, "BON20240106001"),
            (5, "Gym Membership - January", 2000, 0, "GYM202401"),
            (4, "Book Purchase - Amazon", 899, 0, "AMZ20240104002"),
            (3, "Refund - Cancelled Order", 0, 1299, "REF20240103001"),
            (2, "ATM Withdrawal - Airport Branch", 3000, 0, "ATM20240102001"),
            (1, "Utility Bill - Water Supply", 450, 0, "BILL20240101001"),
        ]
        
        for days_ago, desc, debit, credit, ref in transaction_data:
            tx_type = "debit" if debit > 0 else "credit"
            transactions.append(
                Transaction(
                    transaction_date=base_date - timedelta(days=days_ago),
                    description=desc,
                    debit_amount=Decimal(str(debit)),
                    credit_amount=Decimal(str(credit)),
                    transaction_type=tx_type,
                    reference_id=ref,
                    account_number="1234567890",
                    created_at=base_date - timedelta(days=days_ago)
                )
            )
        
        db.add_all(transactions)
        db.commit()
        
        # Calculate totals for summary
        total_credits = sum(t.credit_amount for t in transactions)
        total_debits = sum(t.debit_amount for t in transactions)
        closing_balance = total_credits - total_debits
        
        print(f"  ✓ Created {len(transactions)} transactions")
        print(f"  ✓ Opening Balance: ₹25,000.00")
        
        print("\n" + "=" * 70)
        print("✅ DATABASE SETUP COMPLETED SUCCESSFULLY!")
        print("=" * 70)
        print(f"\n📊 Summary:")
        print(f"  • Total Transactions: {len(transactions)}")
        print(f"  • Total Credits: ₹{total_credits:,.2f}")
        print(f"  • Total Debits: ₹{total_debits:,.2f}")
        print(f"  • Closing Balance: ₹{closing_balance:,.2f}")
        print(f"\n💡 Note: Closing balance is calculated dynamically in the UI")
        print(f"         (NOT stored in database)")
        print("\n")
        
    except Exception as e:
        print(f"\n❌ Error during setup: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    setup_database()
