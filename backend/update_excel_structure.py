#!/usr/bin/env python3
"""
Script to update Excel file structure and generate 5 years of transaction data
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
from openpyxl import Workbook
from openpyxl.utils.dataframe import dataframe_to_rows

def generate_realistic_transactions(start_date, end_date, opening_balance):
    """Generate realistic banking transactions for 5 years with positive cash flow"""
    
    # Transaction templates
    credit_transactions = [
        ("Salary Credit", "SALARY", 45000, 55000),
        ("Interest Credit", "INT", 500, 1500),
        ("Dividend Credit", "DIV", 1000, 5000),
        ("Refund Credit", "REF", 100, 2000),
        ("Transfer Credit", "TRF", 1000, 10000),
        ("Bonus Credit", "BONUS", 5000, 15000),
        ("Freelance Payment", "FREELANCE", 2000, 8000),
    ]
    
    debit_transactions = [
        ("ATM Withdrawal", "ATM", 1000, 8000),  # Reduced max
        ("Online Transfer", "TRF", 500, 15000),  # Reduced max
        ("Bill Payment - Electricity", "BILL", 800, 2500),
        ("Bill Payment - Mobile", "BILL", 200, 800),
        ("Bill Payment - Internet", "BILL", 500, 1500),
        ("Shopping - Amazon", "SHOP", 500, 4000),  # Reduced max
        ("Shopping - Flipkart", "SHOP", 300, 2500),  # Reduced max
        ("Grocery Shopping", "SHOP", 1000, 3500),  # Reduced max
        ("Fuel Payment", "FUEL", 1000, 2500),  # Reduced max
        ("Restaurant Payment", "REST", 200, 1200),  # Reduced max
        ("Medical Expenses", "MED", 500, 3000),  # Reduced max
        ("Insurance Premium", "INS", 2000, 6000),  # Reduced max
        ("Loan EMI", "EMI", 8000, 12000),  # Reduced max
        ("Credit Card Payment", "CC", 2000, 15000),  # Reduced max
        ("Utility Bills", "UTIL", 300, 1000),  # Reduced max
        ("Gym Membership", "GYM", 1000, 2500),  # Reduced max
        ("Movie Tickets", "ENT", 200, 600),  # Reduced max
        ("Online Subscription", "SUB", 100, 400),  # Reduced max
    ]
    
    transactions = []
    current_balance = opening_balance
    current_date = start_date
    transaction_id = 1
    
    # FIRST TRANSACTION: Opening Balance Deposit on Jan 1, 2022
    transactions.append({
        '#': transaction_id,
        'Date': current_date.strftime('%d-%b-%Y'),
        'Description': 'Opening Balance - Initial Deposit',
        'Debit (₹)': np.nan,
        'Credit (₹)': round(opening_balance, 2),
        'Balance (₹)': round(current_balance, 2),
        'Type': 'CREDIT',
        'Reference ID': f'OB{current_date.strftime("%Y%m%d")}{transaction_id:03d}',
        'Status': 'SUCCESS',
        'Narration': 'Account Opening Balance'
    })
    transaction_id += 1
    
    # Track monthly totals to ensure positive cash flow
    monthly_credits = opening_balance  # Include opening balance in first month
    monthly_debits = 0
    current_month = start_date.month
    current_year = start_date.year
    
    # Generate transactions
    while current_date <= end_date:
        # Reset monthly counters when month changes
        if current_date.month != current_month or current_date.year != current_year:
            current_month = current_date.month
            current_year = current_date.year
            monthly_credits = 0
            monthly_debits = 0
        
        # Monthly salary on 1st of each month (but not on the very first day since we have opening balance)
        if current_date.day == 1 and current_date != start_date:
            salary_amount = random.uniform(45000, 55000)
            current_balance += salary_amount
            monthly_credits += salary_amount
            transactions.append({
                '#': transaction_id,
                'Date': current_date.strftime('%d-%b-%Y'),
                'Description': 'Salary Credit - Monthly',
                'Debit (₹)': np.nan,
                'Credit (₹)': round(salary_amount, 2),
                'Balance (₹)': round(current_balance, 2),
                'Type': 'CREDIT',
                'Reference ID': f'SAL{current_date.strftime("%Y%m%d")}{transaction_id:03d}',
                'Status': 'SUCCESS',
                'Narration': 'Monthly Salary'
            })
            transaction_id += 1
        
        # Random transactions (1-3 per week, but controlled)
        if random.random() < 0.5:  # 50% chance of transaction on any day
            transaction_count = random.randint(1, 2)  # Reduced frequency
            
            for _ in range(transaction_count):
                # Calculate safe spending limit (ensure we don't overspend)
                available_balance = current_balance - 10000  # Keep minimum balance
                
                # 75% debit, 25% credit (excluding salary)
                if random.random() < 0.75 and available_balance > 5000:
                    # Debit transaction - but limit amount based on monthly cash flow
                    desc, t_type, min_amt, max_amt = random.choice(debit_transactions)
                    
                    # Ensure we don't spend more than 70% of monthly credits
                    max_safe_amount = min(max_amt, available_balance * 0.1, (monthly_credits * 0.7 - monthly_debits) if monthly_credits > 0 else max_amt)
                    
                    if max_safe_amount > min_amt:
                        amount = random.uniform(min_amt, max_safe_amount)
                        
                        if current_balance >= amount + 5000:  # Ensure minimum balance
                            current_balance -= amount
                            monthly_debits += amount
                            transactions.append({
                                '#': transaction_id,
                                'Date': current_date.strftime('%d-%b-%Y'),
                                'Description': desc,
                                'Debit (₹)': round(amount, 2),
                                'Credit (₹)': np.nan,
                                'Balance (₹)': round(current_balance, 2),
                                'Type': 'DEBIT',
                                'Reference ID': f'{t_type}{current_date.strftime("%Y%m%d")}{transaction_id:03d}',
                                'Status': 'SUCCESS',
                                'Narration': desc.split(' - ')[-1] if ' - ' in desc else desc
                            })
                            transaction_id += 1
                else:
                    # Credit transaction (non-salary) - add some extra income
                    desc, t_type, min_amt, max_amt = random.choice(credit_transactions[1:])  # Exclude salary
                    amount = random.uniform(min_amt, max_amt)
                    current_balance += amount
                    monthly_credits += amount
                    transactions.append({
                        '#': transaction_id,
                        'Date': current_date.strftime('%d-%b-%Y'),
                        'Description': desc,
                        'Debit (₹)': np.nan,
                        'Credit (₹)': round(amount, 2),
                        'Balance (₹)': round(current_balance, 2),
                        'Type': 'CREDIT',
                        'Reference ID': f'{t_type}{current_date.strftime("%Y%m%d")}{transaction_id:03d}',
                        'Status': 'SUCCESS',
                        'Narration': desc
                    })
                    transaction_id += 1
        
        current_date += timedelta(days=1)
    
    return transactions

def create_updated_excel():
    """Create updated Excel file with proper structure"""
    
    # Sheet 1: User & Account Details
    user_account_data = {
        'Field': [
            'Customer ID', 'Name', 'Email', 'Phone', 'Password',
            'Account Number', 'Account Type', 'Branch', 'IFSC Code', 
            'Opening Balance (₹)', 'Data Period',
            'Door Number', 'Street Address', 'Landmark', 'Area', 
            'City', 'State', 'Pincode'
        ],
        'Value': [
            '251850705', 'Jothimalar', 'jothimalar1227@gmail.com', '9894869279', 'test1234',
            '50100234567890', 'SAVINGS', 'R.K.SALAI', 'HDFC0001097',
            '25000.00', '01-Jan-2022 to 12-Mar-2026',
            '12', 'Anna Nagar', 'Near Metro Station', 'Anna Nagar',
            'Chennai', 'Tamil Nadu', '600040'
        ]
    }
    
    # Generate transactions for 5 years
    start_date = datetime(2022, 1, 1)
    end_date = datetime(2026, 3, 12)
    opening_balance = 25000.00
    
    print("Generating 5 years of transaction data...")
    transactions = generate_realistic_transactions(start_date, end_date, opening_balance)
    
    # Create transactions DataFrame
    transactions_df = pd.DataFrame(transactions)
    
    # Calculate yearly summary
    transactions_df['Year'] = pd.to_datetime(transactions_df['Date'], format='%d-%b-%Y').dt.year
    
    summary_data = []
    for year in range(2022, 2027):
        year_data = transactions_df[transactions_df['Year'] == year]
        if len(year_data) > 0:
            total_credits = year_data['Credit (₹)'].fillna(0).sum()
            total_debits = year_data['Debit (₹)'].fillna(0).sum()
            net_flow = total_credits - total_debits
            transaction_count = len(year_data)
            
            summary_data.append({
                'Year': year,
                'Total Credits (₹)': round(total_credits, 2),
                'Total Debits (₹)': round(total_debits, 2),
                'Net Flow (₹)': round(net_flow, 2),
                'No. of Transactions': transaction_count
            })
    
    # Create Excel file
    with pd.ExcelWriter('user_account_and_transactions_data.xlsx', engine='openpyxl') as writer:
        # Sheet 1: User & Account Details
        pd.DataFrame(user_account_data).to_excel(writer, sheet_name='User & Account Details', index=False)
        
        # Sheet 2: Transactions (remove Year column before saving)
        transactions_df.drop('Year', axis=1).to_excel(writer, sheet_name='Transactions', index=False)
        
        # Sheet 3: Summary
        pd.DataFrame(summary_data).to_excel(writer, sheet_name='Summary', index=False)
    
    print(f"✅ Created updated Excel file with {len(transactions)} transactions")
    print(f"📅 Date range: {start_date.strftime('%d-%b-%Y')} to {end_date.strftime('%d-%b-%Y')}")
    print(f"💰 Opening Balance: ₹{opening_balance:,.2f}")
    print(f"💰 Final Balance: ₹{transactions[-1]['Balance (₹)']:,.2f}")
    
    return transactions_df, summary_data

if __name__ == "__main__":
    create_updated_excel()