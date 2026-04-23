"""List all transactions in database"""
from sqlalchemy import text
from app.database import SessionLocal

def list_all_transactions():
    """List all transactions grouped by account"""
    db = SessionLocal()
    
    try:
        # Get distinct account numbers with transaction counts
        result = db.execute(text("""
            SELECT account_number, COUNT(*) as txn_count
            FROM transactions
            GROUP BY account_number
            ORDER BY txn_count DESC
        """))
        
        accounts_with_txns = result.fetchall()
        
        if not accounts_with_txns:
            print("❌ No transactions found in database")
            return
        
        print(f"✅ Found transactions for {len(accounts_with_txns)} account(s):")
        print("="*80)
        
        for acc_num, count in accounts_with_txns:
            print(f"\nAccount: {acc_num}")
            print(f"Total Transactions: {count}")
            
            # Get sample transactions
            result = db.execute(text("""
                SELECT transaction_date, description, transaction_type, debit_amount, credit_amount
                FROM transactions
                WHERE account_number = :account_number
                ORDER BY transaction_date DESC
                LIMIT 3
            """), {"account_number": acc_num})
            
            sample_txns = result.fetchall()
            print("Sample transactions:")
            for txn in sample_txns:
                date = txn[0].strftime("%Y-%m-%d") if txn[0] else "N/A"
                desc = txn[1][:40] if txn[1] else "N/A"
                txn_type = txn[2] or "N/A"
                debit = float(txn[3]) if txn[3] else 0
                credit = float(txn[4]) if txn[4] else 0
                print(f"  {date} | {txn_type:6} | D:₹{debit:8,.2f} C:₹{credit:8,.2f} | {desc}")
            print("-"*80)
        
        # Check which customers own these accounts
        print("\n" + "="*80)
        print("Checking account ownership:")
        print("="*80)
        
        for acc_num, count in accounts_with_txns:
            result = db.execute(text("""
                SELECT customer_id, account_type, balance
                FROM accounts
                WHERE account_number = :account_number
            """), {"account_number": acc_num})
            
            account = result.fetchone()
            if account:
                print(f"Account {acc_num}: Customer {account[0]} | {account[1]} | Balance: ₹{float(account[2]):,.2f} | {count} txns")
            else:
                print(f"Account {acc_num}: ⚠️ No account record found (orphaned transactions)")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    list_all_transactions()
