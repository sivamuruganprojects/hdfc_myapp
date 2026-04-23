"""Add dummy narrations to existing transactions"""
import random
from sqlalchemy import text
from app.database import SessionLocal

# List of realistic narrations for different transaction types
NARRATIONS = {
    'initial_deposit': [
        "Account opening deposit",
        "Initial account funding",
        "Welcome bonus credit",
        "Account activation amount",
        "Opening balance credit"
    ],
    'transfer_debit': [
        "Rent payment for the month",
        "Utility bill payment",
        "Grocery shopping expenses",
        "Medical expenses",
        "Education fee payment",
        "Insurance premium payment",
        "Loan EMI payment",
        "Credit card bill payment",
        "Online shopping payment",
        "Restaurant bill payment",
        "Fuel expenses",
        "Mobile recharge",
        "Internet bill payment",
        "Electricity bill payment",
        "Water bill payment",
        "Gas cylinder payment",
        "Maintenance charges",
        "Subscription renewal",
        "Gift for family member",
        "Birthday celebration expenses",
        "Travel booking payment",
        "Hotel accommodation payment",
        "Movie tickets booking",
        "Gym membership fee",
        "Salon services payment"
    ],
    'transfer_credit': [
        "Salary credit",
        "Freelance project payment",
        "Refund received",
        "Gift received from family",
        "Bonus payment",
        "Investment returns",
        "Rental income",
        "Commission received",
        "Reimbursement received",
        "Prize money received",
        "Dividend credit",
        "Interest credit",
        "Cashback received",
        "Reward points redemption",
        "Payment received from client"
    ]
}

def add_dummy_narrations():
    """Add random narrations to existing transactions"""
    db = SessionLocal()
    
    try:
        print("Adding dummy narrations to existing transactions...")
        print("="*60)
        
        # Get all transactions without narration
        result = db.execute(text("""
            SELECT id, description, transaction_type, debit_amount, credit_amount
            FROM transactions
            WHERE narration IS NULL OR narration = ''
        """))
        
        transactions = result.fetchall()
        
        if not transactions:
            print("✓ No transactions found without narration")
            return
        
        print(f"Found {len(transactions)} transactions without narration")
        print("Adding random narrations...\n")
        
        updated_count = 0
        
        for txn in transactions:
            txn_id, description, txn_type, debit_amt, credit_amt = txn
            
            # Determine narration based on transaction type
            if "Initial Deposit" in description or "Account Opening" in description:
                narration = random.choice(NARRATIONS['initial_deposit'])
            elif txn_type == 'debit' or float(debit_amt or 0) > 0:
                narration = random.choice(NARRATIONS['transfer_debit'])
            elif txn_type == 'credit' or float(credit_amt or 0) > 0:
                narration = random.choice(NARRATIONS['transfer_credit'])
            else:
                narration = random.choice(NARRATIONS['transfer_debit'])
            
            # Update transaction with narration
            db.execute(text("""
                UPDATE transactions
                SET narration = :narration
                WHERE id = :id
            """), {"narration": narration, "id": txn_id})
            
            updated_count += 1
            
            # Print progress every 10 transactions
            if updated_count % 10 == 0:
                print(f"  Updated {updated_count} transactions...")
        
        db.commit()
        
        print(f"\n✓ Updated {updated_count} transactions with narrations")
        print("="*60)
        
        # Verify update
        result = db.execute(text("""
            SELECT COUNT(*) 
            FROM transactions 
            WHERE narration IS NULL OR narration = ''
        """))
        remaining = result.fetchone()[0]
        
        print(f"\nVerification:")
        print(f"  Total transactions updated: {updated_count}")
        print(f"  Transactions without narration: {remaining}")
        
        if remaining == 0:
            print("\n✅ All transactions now have narrations!")
        
        # Show sample narrations
        print("\nSample narrations added:")
        result = db.execute(text("""
            SELECT description, narration
            FROM transactions
            WHERE narration IS NOT NULL
            LIMIT 5
        """))
        
        for desc, narr in result:
            print(f"  - {desc[:50]}... → '{narr}'")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    add_dummy_narrations()
