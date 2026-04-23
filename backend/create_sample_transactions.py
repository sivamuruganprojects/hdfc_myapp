"""Create sample transactions for each user"""
from sqlalchemy import text
from datetime import datetime, timedelta
from decimal import Decimal
from app.database import SessionLocal
from app.models.account import Account
from app.models.transaction import Transaction
from app.models.beneficiary import Beneficiary
import random

def generate_reference_id(prefix="TRF"):
    """Generate transaction reference ID"""
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    random_suffix = str(random.randint(1000, 9999))
    return f"{prefix}{timestamp}{random_suffix}"

def create_sample_transactions():
    """Create sample transactions for each user"""
    db = SessionLocal()
    
    try:
        print("Creating sample transactions for users...")
        print("="*80)
        
        # Get all accounts
        accounts = db.query(Account).all()
        
        if len(accounts) < 2:
            print("❌ Need at least 2 accounts to create transactions")
            return
        
        # Sample narrations
        narrations = [
            "Payment for dinner",
            "Rent payment",
            "Birthday gift",
            "Loan repayment",
            "Shopping expenses",
            "Movie tickets",
            "Grocery shopping",
            "Utility bill payment",
            "Travel expenses",
            "Medical expenses"
        ]
        
        created_transactions = []
        
        # Create 2 transactions for each account (1 sent, 1 received)
        for i, from_account in enumerate(accounts):
            # Get beneficiaries for this account
            beneficiaries = db.query(Beneficiary).filter(
                Beneficiary.customer_id == from_account.customer_id,
                Beneficiary.status == "ACTIVE"
            ).all()
            
            if not beneficiaries:
                print(f"⚠️  Account {from_account.account_number} has no beneficiaries, skipping...")
                continue
            
            # Select a random beneficiary
            beneficiary = random.choice(beneficiaries)
            to_account_number = beneficiary.beneficiary_account
            
            # Get the destination account
            to_account = db.query(Account).filter(
                Account.account_number == to_account_number
            ).first()
            
            if not to_account:
                print(f"⚠️  Beneficiary account {to_account_number} not found, skipping...")
                continue
            
            # Random amount between 500 and 5000
            amount = Decimal(str(random.randint(500, 5000)))
            
            # Check if sender has sufficient balance
            if from_account.balance < amount:
                amount = from_account.balance / 2  # Transfer half of balance
                if amount < 100:
                    print(f"⚠️  Account {from_account.account_number} has insufficient balance, skipping...")
                    continue
            
            # Random narration
            narration = random.choice(narrations)
            
            # Generate reference ID
            reference_id = generate_reference_id("TRF")
            
            # Transaction date (random in last 7 days)
            days_ago = random.randint(0, 7)
            txn_date = datetime.utcnow() - timedelta(days=days_ago)
            
            # Debit from sender
            from_account.balance -= amount
            debit_balance = from_account.balance
            
            debit_txn = Transaction(
                transaction_date=txn_date,
                description=f"Transfer to {beneficiary.beneficiary_name}",
                debit_amount=amount,
                credit_amount=Decimal("0.00"),
                balance=debit_balance,
                transaction_type="debit",
                reference_id=reference_id,
                account_number=from_account.account_number,
                to_account=to_account_number,
                narration=narration,
                status="SUCCESS",
                created_at=txn_date
            )
            
            # Credit to receiver
            to_account.balance += amount
            credit_balance = to_account.balance
            
            # Get sender name
            sender_result = db.execute(text("""
                SELECT name FROM users WHERE customer_id = :customer_id
            """), {"customer_id": from_account.customer_id})
            sender_row = sender_result.fetchone()
            sender_name = sender_row[0] if sender_row else "Unknown"
            
            credit_txn = Transaction(
                transaction_date=txn_date,
                description=f"Transfer from {sender_name}",
                debit_amount=Decimal("0.00"),
                credit_amount=amount,
                balance=credit_balance,
                transaction_type="credit",
                reference_id=reference_id,
                account_number=to_account_number,
                to_account=from_account.account_number,
                narration=narration,
                status="SUCCESS",
                created_at=txn_date
            )
            
            db.add(debit_txn)
            db.add(credit_txn)
            
            created_transactions.append({
                "from_account": from_account.account_number,
                "to_account": to_account_number,
                "amount": float(amount),
                "narration": narration,
                "reference_id": reference_id,
                "date": txn_date.strftime("%Y-%m-%d")
            })
            
            print(f"✅ Transfer: {sender_name} → {beneficiary.beneficiary_name}")
            print(f"   Amount: ₹{float(amount):,.2f}")
            print(f"   Narration: {narration}")
            print(f"   Reference: {reference_id}")
            print("-"*80)
        
        db.commit()
        
        print("\n" + "="*80)
        print(f"✅ Successfully created {len(created_transactions)} transfer(s)")
        print(f"   Total transactions: {len(created_transactions) * 2} (debit + credit)")
        print("="*80)
        
        # Summary
        print("\n📋 Transaction Summary:")
        print("="*80)
        
        for txn in created_transactions:
            print(f"\n💸 {txn['date']}")
            print(f"   From: {txn['from_account']}")
            print(f"   To:   {txn['to_account']}")
            print(f"   Amount: ₹{txn['amount']:,.2f}")
            print(f"   Narration: {txn['narration']}")
            print(f"   Reference: {txn['reference_id']}")
        
        # Show updated balances
        print("\n" + "="*80)
        print("💰 Updated Account Balances:")
        print("="*80)
        
        for account in accounts:
            db.refresh(account)
            result = db.execute(text("""
                SELECT name FROM users WHERE customer_id = :customer_id
            """), {"customer_id": account.customer_id})
            row = result.fetchone()
            name = row[0] if row else "Unknown"
            
            print(f"   {name:20} | {account.account_number} | ₹{float(account.balance):,.2f}")
        
        print("\n" + "="*80)
        print("💡 Next Steps:")
        print("="*80)
        print("   1. Login: http://127.0.0.1:8000/login2")
        print("   2. Password: test")
        print("   3. View dashboard to see updated balance")
        print("   4. View statement to see all transactions")
        print("   5. Make more transfers!")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_sample_transactions()
