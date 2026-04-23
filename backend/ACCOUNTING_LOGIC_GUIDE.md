# 🏦 Banking Transactions - Proper Accounting Logic

## Overview
This system implements proper double-entry accounting principles for banking transactions.

## Core Principles

### 1. Debit and Credit Amounts
- **Debit Amount**: Money going OUT of the account (always ≥ 0)
- **Credit Amount**: Money coming INTO the account (always ≥ 0)
- **Never negative**: Both amounts are always positive or zero

### 2. Closing Balance Calculation
```
Closing Balance = Total Credits - Total Debits
```

**Important**: Closing balance is:
- ✓ Calculated dynamically in the application
- ✓ NOT stored in the database
- ✓ Computed for each transaction based on all prior transactions

### 3. Transaction Types
- **Credit Transaction**: credit_amount > 0, debit_amount = 0
- **Debit Transaction**: debit_amount > 0, credit_amount = 0

## Database Schema

### Transactions Table
```sql
CREATE TABLE transactions (
    id SERIAL PRIMARY KEY,
    transaction_date TIMESTAMP NOT NULL,
    description TEXT NOT NULL,
    debit_amount NUMERIC(10,2) NOT NULL DEFAULT 0,
    credit_amount NUMERIC(10,2) NOT NULL DEFAULT 0,
    transaction_type VARCHAR(20),
    reference_id VARCHAR(100),
    account_number VARCHAR(32),
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);
```

**Key Points**:
- NO `closing_balance` or `balance_after` column
- Both debit and credit amounts have DEFAULT 0
- All amounts are NUMERIC(10,2) for precision

## Example Transactions

### Opening Balance
```json
{
  "transaction_date": "2024-01-01",
  "description": "Opening Balance",
  "debit_amount": 0.00,
  "credit_amount": 25000.00,
  "transaction_type": "credit",
  "reference_id": "OB001"
}
```
**Closing Balance**: ₹25,000.00

### Salary Credit
```json
{
  "transaction_date": "2024-01-15",
  "description": "Salary Credit - January 2024",
  "debit_amount": 0.00,
  "credit_amount": 45000.00,
  "transaction_type": "credit",
  "reference_id": "SAL202401"
}
```
**Closing Balance**: ₹25,000 + ₹45,000 = ₹70,000.00

### ATM Withdrawal
```json
{
  "transaction_date": "2024-01-16",
  "description": "ATM Withdrawal - Main Street",
  "debit_amount": 5000.00,
  "credit_amount": 0.00,
  "transaction_type": "debit",
  "reference_id": "ATM001"
}
```
**Closing Balance**: ₹70,000 - ₹5,000 = ₹65,000.00

## API Response Format

```json
{
  "transactions": [
    {
      "id": 1,
      "transaction_date": "2024-01-16",
      "description": "ATM Withdrawal",
      "debit_amount": 5000.00,
      "credit_amount": 0.00,
      "transaction_type": "debit",
      "reference_id": "ATM001",
      "closing_balance": 65000.00
    }
  ],
  "total": 29,
  "page": 1,
  "page_size": 10
}
```

**Note**: `closing_balance` is calculated by the API, not from database.

## Calculation Logic

### Backend (Python)
```python
def calculate_closing_balance(transaction_id: int, transaction_date: datetime) -> Decimal:
    """Calculate closing balance up to and including this transaction"""
    prior_txns = db.query(Transaction).filter(
        or_(
            Transaction.transaction_date < transaction_date,
            (Transaction.transaction_date == transaction_date) & 
            (Transaction.id <= transaction_id)
        )
    ).all()
    
    total_credits = sum(t.credit_amount for t in prior_txns)
    total_debits = sum(t.debit_amount for t in prior_txns)
    return total_credits - total_debits
```

### Frontend (JavaScript)
```javascript
// Running balance calculation
let runningBalance = 0;
transactions.forEach(txn => {
    runningBalance += txn.credit_amount;
    runningBalance -= txn.debit_amount;
    txn.closing_balance = runningBalance;
});
```

## Accounting Rules

### Rule 1: One Amount is Always Zero
Every transaction has EITHER:
- debit_amount > 0 AND credit_amount = 0, OR
- credit_amount > 0 AND debit_amount = 0

**Never both non-zero** (this is a single-entry system for simplicity)

### Rule 2: No Negative Amounts
```sql
-- Constraint to enforce
CHECK (debit_amount >= 0 AND credit_amount >= 0)
```

### Rule 3: Balance Calculation Order
Always calculate in chronological order:
1. Order by transaction_date ASC
2. For same date, order by id ASC
3. Calculate running total

## Common Scenarios

### Scenario 1: Account Statement
```
Date       | Description        | Debit    | Credit   | Balance
-----------|-------------------|----------|----------|----------
2024-01-01 | Opening Balance   | 0.00     | 25000.00 | 25000.00
2024-01-15 | Salary Credit     | 0.00     | 45000.00 | 70000.00
2024-01-16 | ATM Withdrawal    | 5000.00  | 0.00     | 65000.00
2024-01-17 | Bill Payment      | 1250.00  | 0.00     | 63750.00
```

### Scenario 2: Refund
```json
{
  "description": "Refund - Product Return",
  "debit_amount": 0.00,
  "credit_amount": 2500.00,
  "transaction_type": "credit"
}
```
Money comes back → Credit transaction

### Scenario 3: Transfer Out
```json
{
  "description": "Transfer to John Doe",
  "debit_amount": 8000.00,
  "credit_amount": 0.00,
  "transaction_type": "debit"
}
```
Money goes out → Debit transaction

## Benefits of This Approach

### 1. Data Integrity
- ✓ No stored balance = no inconsistency
- ✓ Balance always calculated from source data
- ✓ Easy to audit and verify

### 2. Flexibility
- ✓ Can recalculate balance at any point
- ✓ Can filter transactions and still get correct balance
- ✓ Easy to implement date range queries

### 3. Simplicity
- ✓ Clear debit/credit separation
- ✓ No complex update logic
- ✓ Easy to understand and maintain

### 4. Accuracy
- ✓ No rounding errors accumulation
- ✓ Precise decimal calculations
- ✓ Audit trail preserved

## Testing

### Verify Accounting Equation
```python
total_credits = sum(all credit_amounts)
total_debits = sum(all debit_amounts)
closing_balance = total_credits - total_debits

# Should match last transaction's calculated balance
assert closing_balance == last_transaction.closing_balance
```

### Check for Negative Amounts
```sql
SELECT * FROM transactions 
WHERE debit_amount < 0 OR credit_amount < 0;
-- Should return 0 rows
```

### Verify Balance Calculation
```python
# Manual calculation
balance = 0
for txn in transactions_ordered_by_date:
    balance += txn.credit_amount
    balance -= txn.debit_amount
    assert balance == calculate_closing_balance(txn.id, txn.transaction_date)
```

## Migration from Old Schema

If you have old data with `balance_after` column:

```sql
-- Remove old column
ALTER TABLE transactions DROP COLUMN IF EXISTS balance_after;
ALTER TABLE transactions DROP COLUMN IF EXISTS amount;

-- Ensure proper columns exist
ALTER TABLE transactions 
ADD COLUMN IF NOT EXISTS debit_amount NUMERIC(10,2) DEFAULT 0;

ALTER TABLE transactions 
ADD COLUMN IF NOT EXISTS credit_amount NUMERIC(10,2) DEFAULT 0;
```

## Performance Considerations

### For Large Datasets
If you have millions of transactions, consider:

1. **Indexed Queries**
```sql
CREATE INDEX idx_txn_date ON transactions(transaction_date);
CREATE INDEX idx_txn_account ON transactions(account_number);
```

2. **Cached Balance**
For display purposes only, cache the current balance:
```python
# Cache in Redis or application memory
current_balance = calculate_total_balance()
cache.set('account_balance', current_balance, ttl=300)
```

3. **Pagination**
Always paginate large result sets:
```python
# Calculate balance only for displayed transactions
# Not for all transactions
```

## Summary

✅ **DO**:
- Store debit_amount and credit_amount as positive numbers
- Calculate closing_balance dynamically
- Use proper transaction_date ordering
- Validate amounts are non-negative

❌ **DON'T**:
- Store closing_balance in database
- Use negative amounts
- Update balances on every transaction
- Mix debit and credit in same transaction

---

**Remember**: In proper accounting, the balance is always a derived value, not a stored value!
