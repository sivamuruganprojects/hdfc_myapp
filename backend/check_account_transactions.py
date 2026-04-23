"""Check transactions for account 50100186089670"""

from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.transaction import Transaction
from app.models.account import Account


def check_transactions():
    """Check transactions for the account"""
    
    db = SessionLocal()
    
    try:
        account_number = "50100186089670"
        
        # Find the account
        account = db.query(Account).filter(Account.account_number == account_number).first()
        
        if not account:
            print(f"❌ Account {account_number} not found!")
            return
        
        print(f"✓ Found account: {account_number}")
        print(f"  Customer ID: {account.customer_id}")
        print(f"  Balance: ₹{account.balance}")
        
        # Count transactions
        txn_count = db.query(Transaction).filter(
            Transaction.account_number == account_number
        ).count()
        
        print(f"\n📊 Total transactions: {txn_count}")
        
        if txn_count > 0:
            # Get first 5 and last 5 transactions
            print("\n📝 First 5 transactions:")
            first_txns = db.query(Transaction).filter(
                Transaction.account_number == account_number
            ).order_by(Transaction.transaction_date.asc()).limit(5).all()
            
            for txn in first_txns:
                txn_type = "Credit" if txn.credit_amount > 0 else "Debit"
                amount = txn.credit_amount if txn.credit_amount > 0 else txn.debit_amount
                print(f"  {txn.transaction_date.date()} | {txn_type} | ₹{amount} | {txn.description}")
            
            print("\n📝 Last 5 transactions:")
            last_txns = db.query(Transaction).filter(
                Transaction.account_number == account_number
            ).order_by(Transaction.transaction_date.desc()).limit(5).all()
            
            for txn in last_txns:
                txn_type = "Credit" if txn.credit_amount > 0 else "Debit"
                amount = txn.credit_amount if txn.credit_amount > 0 else txn.debit_amount
                print(f"  {txn.transaction_date.date()} | {txn_type} | ₹{amount} | {txn.description}")
            
            # Date range
            first_date = first_txns[0].transaction_date.date()
            last_date = last_txns[0].transaction_date.date()
            print(f"\n📅 Date range: {first_date} to {last_date}")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    print("=" * 70)
    print("Checking Account Transactions")
    print("=" * 70)
    check_transactions()
    print("=" * 70)
