# Database Setup Guide

## Overview
This guide explains how to set up the transactions database with proper schema and realistic data.

## Schema Changes

### New Columns Added
- `debit_amount` - DECIMAL(14,2) - Always positive, represents money going out
- `credit_amount` - DECIMAL(14,2) - Always positive, represents money coming in
- `amount` - DECIMAL(14,2) - Kept for backward compatibility

### Key Improvements
✓ No more minus values - all amounts are positive
✓ Clear separation between debits and credits
✓ Proper running balance calculation
✓ Realistic transaction descriptions

## Setup Instructions

### Option 1: Complete Setup (Recommended)
Run the complete setup script that handles everything:

```bash
cd backend
python setup_database.py
```

This will:
1. Create/update database tables
2. Add debit_amount and credit_amount columns if missing
3. Clear old incorrect data
4. Seed with realistic transactions starting from ₹25,000 opening deposit

### Option 2: Manual Steps

#### Step 1: Migrate Schema
```bash
python migrate_db.py
```

#### Step 2: Seed Data
```bash
python seed.py
```

## Expected Result

After setup, you should have:
- **Opening Balance**: ₹25,000 (credit transaction)
- **19 Sample Transactions**: Mix of realistic debits and credits
- **Final Balance**: Calculated correctly based on all transactions
- **No Minus Values**: All debit_amount and credit_amount values are ≥ 0

## Sample Data Included

The seed data includes realistic transactions like:
- Salary credits
- ATM withdrawals
- Online shopping
- Utility payments
- Rent payments
- Refunds
- Investment returns
- And more...

## Verification

After running the setup, verify the data:

```bash
# Check transaction count
SELECT COUNT(*) FROM transactions;

# Check opening balance
SELECT * FROM transactions ORDER BY date ASC LIMIT 1;

# Verify no negative amounts
SELECT * FROM transactions WHERE debit_amount < 0 OR credit_amount < 0;
```

## API Changes

The transactions API now returns:
```json
{
  "id": 1,
  "account_number": "1234567890",
  "date": "2024-02-16",
  "type": "credit",
  "amount": 25000.00,
  "debit_amount": 0.00,
  "credit_amount": 25000.00,
  "description": "Opening deposit",
  "balance_after": 25000.00
}
```

## Troubleshooting

### If columns already exist
The migration script checks for existing columns and skips if already present.

### If you need to reset everything
```bash
# Drop and recreate (WARNING: deletes all data)
python setup_database.py
```

### Database connection issues
Check your `DATABASE_URL` in `.env` file or environment variables.
