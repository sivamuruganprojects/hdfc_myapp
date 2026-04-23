"""Add initial deposit transactions for existing accounts"""
from sqlalchemy import text
from datetime import datetime
from decimal import Decimal
from app.database import SessionLocal
from app.models.transaction import Transaction

def seed_account_transactions():
    """Add initial deposit transaction for each account that doesn't have transactions"""
    db = SessionLocal()
    
    try:
        print("Seeding transactions for existing accounts...")
        print("="*80)
        
        # Get all accounts
        result = db.execute(text("""
            SELECT account_number, customer_id, balance, created_at
            FROM accounts
            ORDER BY created_at
        """))
        
        accounts = result.fetchall()
        
        if not accounts:
            print("❌ No accounts found in database")
            return
        
        print(f"✅ Found {len(accounts)} account(s)")
        
        added_count = 0
        
        for acc_num, cust_id, balance, created_at in accounts:
            # Check if account already has transactions
            result = db.execute(text("""
                SELECT COUNT(*) FROM transactions WHERE account_number = :account_number
            """), {"account_number": acc_num})
            
            txn_count = result.fetchone()[0]
            
            if txn_count > 0:
                print(f"   ⏭️  {acc_num}: Already has {txn_count} transaction(s), skipping")
                continue
            
            # Add initial deposit transaction
            initial_balance = float(balance)
            txn_date = created_at or datetime.utcnow()
            
            transaction = Transaction(
                transaction_date=txn_date,
                description="Initial Deposit - Account Opening",
                debit_amount=Decimal("0.00"),
                credit_amount=Decimal(str(initial_balance)),
                balance=Decimal(str(initial_balance)),
                transaction_type="credit",
                reference_id=f"INIT{acc_num[-6:]}",
                account_number=acc_num,
                narration="Account opening deposit",
                status="SUCCESS",
                created_at=txn_date
            )
            
            db.add(transaction)
            added_count += 1
            
            print(f"   ✅ {acc_num}: Added initial deposit of ₹{initial_balance:,.2f}")
        
        if added_count > 0:
            db.commit()
            print("\n" + "="*80)
            print(f"✅ Successfully added {added_count} initial deposit transaction(s)")
        else:
            print("\n" + "="*80)
            print("ℹ️  No new transactions needed - all accounts already have transactions")
        
        # Verify
        print("\n" + "="*80)
        print("Verification:")
        print("="*80)
        
        for acc_num, cust_id, balance, created_at in accounts:
            result = db.execute(text("""
                SELECT COUNT(*) FROM transactions WHERE account_number = :account_number
            """), {"account_number": acc_num})
            
            txn_count = result.fetchone()[0]
            print(f"   {acc_num} (Customer {cust_id}): {txn_count} transaction(s)")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_account_transactions()
