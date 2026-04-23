"""Generate 3 years of transaction data for Bala and create Excel file"""
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
from datetime import datetime, timedelta
from decimal import Decimal
import random
from app.database import SessionLocal
from app.models.user import User
from app.models.account import Account

# Get Bala's account
db = SessionLocal()
bala = db.query(User).filter(User.name == "Bala").first()
if not bala:
    print("❌ Bala user not found!")
    db.close()
    exit(1)

account = db.query(Account).filter(Account.customer_id == bala.customer_id).first()
if not account:
    print("❌ Bala account not found!")
    db.close()
    exit(1)

print(f"Generating transactions for Bala")
print(f"Customer ID: {bala.customer_id}")
print(f"Account Number: {account.account_number}")

# Transaction templates
salary_credits = [
    ("NEFT/CR/TCS Ltd Salary", 95000),
    ("NEFT/CR/Monthly Salary Credit", 95000),
]

debits = [
    ("NEFT/DR/HDFC Home Loan EMI", 15000),
    ("NEFT/DR/Car Loan EMI", 8000),
    ("UPI/DR/Amazon Shopping", lambda: random.randint(500, 3000)),
    ("UPI/DR/Flipkart Purchase", lambda: random.randint(800, 2500)),
    ("UPI/DR/Swiggy Food Order", lambda: random.randint(200, 600)),
    ("UPI/DR/Zomato Delivery", lambda: random.randint(250, 700)),
    ("ATM/WD/Cash Withdrawal", lambda: random.randint(2000, 8000)),
    ("NEFT/DR/Electricity Bill", lambda: random.randint(1500, 2500)),
    ("NEFT/DR/Water Bill", lambda: random.randint(300, 600)),
    ("NEFT/DR/Internet Bill", 999),
    ("NEFT/DR/Mobile Recharge", 599),
    ("UPI/DR/Petrol Pump", lambda: random.randint(1000, 2500)),
    ("UPI/DR/Grocery Store", lambda: random.randint(1500, 4000)),
    ("UPI/DR/Medical Store", lambda: random.randint(300, 1500)),
    ("CARD/DR/Restaurant Payment", lambda: random.randint(800, 2000)),
    ("UPI/DR/Movie Tickets", lambda: random.randint(400, 1000)),
    ("NEFT/DR/Insurance Premium", 4000),
    ("UPI/DR/Uber Ride", lambda: random.randint(150, 500)),
    ("UPI/DR/Ola Cab", lambda: random.randint(120, 450)),
]

other_credits = [
    ("NEFT/CR/Refund from Amazon", lambda: random.randint(500, 2000)),
    ("NEFT/CR/Interest Credit", lambda: random.randint(100, 500)),
    ("UPI/CR/Payment Received", lambda: random.randint(1000, 5000)),
]

# Generate transactions for 3 years
start_date = datetime(2022, 1, 1)
end_date = datetime(2024, 12, 31)
current_date = start_date
balance = Decimal("50000.00")  # Starting balance

transactions = []
txn_counter = 1

while current_date <= end_date:
    # Salary on 1st of every month
    if current_date.day == 1:
        desc, amount = random.choice(salary_credits)
        amount = Decimal(str(amount))
        balance += amount
        transactions.append({
            'num': txn_counter,
            'date': current_date,
            'description': desc,
            'debit': Decimal("0.00"),
            'credit': amount,
            'balance': balance,
            'type': 'credit',
            'reference_id': f"SAL{current_date.strftime('%Y%m%d')}{random.randint(1000, 9999)}",
            'status': 'SUCCESS',
            'narration': 'Monthly Salary'
        })
        txn_counter += 1
    
    # Home loan EMI on 5th of every month
    if current_date.day == 5:
        desc, amount = ("NEFT/DR/HDFC Home Loan EMI", 15000)
        amount = Decimal(str(amount))
        balance -= amount
        transactions.append({
            'num': txn_counter,
            'date': current_date,
            'description': desc,
            'debit': amount,
            'credit': Decimal("0.00"),
            'balance': balance,
            'type': 'debit',
            'reference_id': f"HOMELOAN{current_date.strftime('%Y%m%d')}{random.randint(1000, 9999)}",
            'status': 'SUCCESS',
            'narration': 'Home Loan EMI'
        })
        txn_counter += 1
    
    # Car loan EMI on 10th of every month
    if current_date.day == 10:
        desc, amount = ("NEFT/DR/Car Loan EMI", 8000)
        amount = Decimal(str(amount))
        balance -= amount
        transactions.append({
            'num': txn_counter,
            'date': current_date,
            'description': desc,
            'debit': amount,
            'credit': Decimal("0.00"),
            'balance': balance,
            'type': 'debit',
            'reference_id': f"CARLOAN{current_date.strftime('%Y%m%d')}{random.randint(1000, 9999)}",
            'status': 'SUCCESS',
            'narration': 'Car Loan EMI'
        })
        txn_counter += 1
    
    # Random transactions (2-5 per week)
    if random.random() < 0.5:  # 50% chance of transaction on any day
        num_txns = random.randint(1, 3)
        for _ in range(num_txns):
            # 85% debit, 15% credit
            if random.random() < 0.85:
                desc, amount = random.choice(debits)
                if callable(amount):
                    amount = amount()
                amount = Decimal(str(amount))
                balance -= amount
                txn_type = 'debit'
                credit_amt = Decimal("0.00")
                debit_amt = amount
                narration = desc.split('/')[-1]
            else:
                desc, amount = random.choice(other_credits)
                if callable(amount):
                    amount = amount()
                amount = Decimal(str(amount))
                balance += amount
                txn_type = 'credit'
                credit_amt = amount
                debit_amt = Decimal("0.00")
                narration = 'Refund/Payment Received'
            
            transactions.append({
                'num': txn_counter,
                'date': current_date,
                'description': desc,
                'debit': debit_amt,
                'credit': credit_amt,
                'balance': balance,
                'type': txn_type,
                'reference_id': f"TXN{current_date.strftime('%Y%m%d')}{random.randint(100000, 999999)}",
                'status': 'SUCCESS',
                'narration': narration
            })
            txn_counter += 1
    
    current_date += timedelta(days=1)

print(f"Generated {len(transactions)} transactions")
print(f"Final balance: ₹{balance:,.2f}")

# Create Excel file
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Transactions"

# Headers
headers = ['#', 'Date', 'Description', 'Debit (₹)', 'Credit (₹)', 'Balance (₹)', 
           'Type', 'Reference ID', 'Status', 'Narration']

# Style headers
header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
header_font = Font(bold=True, color="FFFFFF")

for col, header in enumerate(headers, 1):
    cell = ws.cell(row=1, column=col, value=header)
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal='center', vertical='center')

# Add data
for row_idx, txn in enumerate(transactions, 2):
    ws.cell(row=row_idx, column=1, value=txn['num'])
    ws.cell(row=row_idx, column=2, value=txn['date'].strftime('%d-%b-%Y'))
    ws.cell(row=row_idx, column=3, value=txn['description'])
    ws.cell(row=row_idx, column=4, value=float(txn['debit']))
    ws.cell(row=row_idx, column=5, value=float(txn['credit']))
    ws.cell(row=row_idx, column=6, value=float(txn['balance']))
    ws.cell(row=row_idx, column=7, value=txn['type'])
    ws.cell(row=row_idx, column=8, value=txn['reference_id'])
    ws.cell(row=row_idx, column=9, value=txn['status'])
    ws.cell(row=row_idx, column=10, value=txn['narration'])

# Adjust column widths
ws.column_dimensions['A'].width = 8
ws.column_dimensions['B'].width = 15
ws.column_dimensions['C'].width = 40
ws.column_dimensions['D'].width = 12
ws.column_dimensions['E'].width = 12
ws.column_dimensions['F'].width = 15
ws.column_dimensions['G'].width = 10
ws.column_dimensions['H'].width = 25
ws.column_dimensions['I'].width = 10
ws.column_dimensions['J'].width = 30

# Save file
filename = f"HDFC_Transactions_Bala_{account.account_number}.xlsx"
wb.save(filename)

print(f"\n✅ Excel file created: {filename}")
print(f"\nBala Account Summary:")
print(f"  Customer ID: {bala.customer_id}")
print(f"  Account Number: {account.account_number}")
print(f"  Password: bala123")
print(f"  Total Transactions: {len(transactions)}")
print(f"  Date Range: {start_date.strftime('%d-%b-%Y')} to {end_date.strftime('%d-%b-%Y')}")
print(f"  Final Balance: ₹{balance:,.2f}")

db.close()
