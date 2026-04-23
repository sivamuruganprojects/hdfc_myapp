"""Check transactions for a specific account"""
import sys
from sqlalchemy import text
from app.database import SessionLocal

def check_transactions(account_number=None, customer_id=None):
    """Check transactions for account or customer"""
    db = SessionLocal()
    
    try:
        if customer_id:
            print(f"Checking transactions for customer: {customer_id}")
            print("="*80)
            
            # Get customer's accounts
            result = db.execute(text("""
                SELECT account_number, account_type, balance, customer_id
                FROM accounts
                WHERE customer_id = :customer_id
            """), {"customer_id": customer_id})
            
            accounts = result.fetchall()
            
            if not accounts:
                print(f"❌ No accounts found for customer: {customer_id}")
                return
            
            print(f"✅ Found {len(accounts)} account(s):")
            for acc in accounts:
                print(f"   - {acc[0]} ({acc[1]}) - Balance: ₹{float(acc[2]):,.2f}")
            
            print("\n" + "="*80)
            
            # Get transactions for all accounts
            account_numbers = [acc[0] for acc in accounts]
            placeholders = ','.join([f"'{acc}'" for acc in account_numbers])
            
            result = db.execute(text(f"""
                SELECT 
                    account_number,
                    transaction_date,
                    description,
                    debit_amount,
                    credit_amount,
                    balance,
                    transaction_type,
                    reference_id
                FROM transactions
                WHERE account_number IN ({placeholders})
                ORDER BY transaction_date DESC
                LIMIT 10
            """))
            
            transactions = result.fetchall()
            
            if not transactions:
                print("❌ No transactions found for these accounts")
                print("\nPossible reasons:")
                print("1. Account was just created (no transactions yet)")
                print("2. Transactions exist but for different account numbers")
                print("3. Database not seeded with transaction data")
                return
            
            print(f"✅ Found {len(transactions)} recent transaction(s):")
            print("\n" + "-"*80)
            for txn in transactions:
                date = txn[1].strftime("%Y-%m-%d %H:%M") if txn[1] else "N/A"
                desc = txn[2][:50] if txn[2] else "N/A"
                debit = float(txn[3]) if txn[3] else 0
                credit = float(txn[4]) if txn[4] else 0
                balance = float(txn[5]) if txn[5] else 0
                txn_type = txn[6] or "N/A"
                ref = txn[7] or "N/A"
                
                print(f"Account: {txn[0]}")
                print(f"Date: {date}")
                print(f"Description: {desc}")
                print(f"Type: {txn_type.upper()}")
                print(f"Debit: ₹{debit:,.2f} | Credit: ₹{credit:,.2f} | Balance: ₹{balance:,.2f}")
                print(f"Reference: {ref}")
                print("-"*80)
        
        elif account_number:
            print(f"Checking transactions for account: {account_number}")
            print("="*80)
            
            result = db.execute(text("""
                SELECT COUNT(*) FROM transactions WHERE account_number = :account_number
            """), {"account_number": account_number})
            
            count = result.fetchone()[0]
            print(f"Total transactions: {count}")
            
            if count > 0:
                result = db.execute(text("""
                    SELECT 
                        transaction_date,
                        description,
                        debit_amount,
                        credit_amount,
                        balance,
                        transaction_type
                    FROM transactions
                    WHERE account_number = :account_number
                    ORDER BY transaction_date DESC
                    LIMIT 5
                """), {"account_number": account_number})
                
                transactions = result.fetchall()
                print("\nRecent transactions:")
                for txn in transactions:
                    print(f"  {txn[0]} | {txn[1][:40]} | {txn[5]} | ₹{float(txn[2] or 0):,.2f} / ₹{float(txn[3] or 0):,.2f}")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    if len(sys.argv) > 1:
        arg = sys.argv[1]
        if len(arg) == 9:  # Customer ID (9 digits)
            check_transactions(customer_id=arg)
        else:  # Account number (14 digits)
            check_transactions(account_number=arg)
    else:
        check_transactions(customer_id="490447663")
