#!/usr/bin/env python3
"""
Script to extract all details from the Excel file
"""
import pandas as pd
import numpy as np

def extract_excel_details():
    """Extract all details from the Excel file"""
    excel_file = "HDFC_Transactions_Jothimalar_2022_2026.xlsx"
    
    try:
        # Read all sheets
        excel_data = pd.read_excel(excel_file, sheet_name=None)
        
        print("=" * 60)
        print("EXTRACTING EXCEL DETAILS")
        print("=" * 60)
        
        # Extract Account Info
        account_info = excel_data['Account Info']
        print("\n📋 ACCOUNT INFO DETAILS:")
        print("-" * 30)
        
        # Print all rows to find missing details
        for index, row in account_info.iterrows():
            field = row.iloc[0]
            value = row.iloc[1] if pd.notna(row.iloc[1]) else "NOT FOUND"
            print(f"{field}: {value}")
        
        # Extract first and last transaction dates
        transactions = excel_data['Transactions']
        print(f"\n📅 TRANSACTION DATE RANGE:")
        print("-" * 30)
        print(f"First Transaction: {transactions['Date'].iloc[0]}")
        print(f"Last Transaction: {transactions['Date'].iloc[-1]}")
        print(f"Total Transactions: {len(transactions)}")
        
        # Extract opening balance (first balance)
        first_balance = transactions['Balance (₹)'].iloc[0]
        first_credit = transactions['Credit (₹)'].iloc[0] if pd.notna(transactions['Credit (₹)'].iloc[0]) else 0
        first_debit = transactions['Debit (₹)'].iloc[0] if pd.notna(transactions['Debit (₹)'].iloc[0]) else 0
        
        # Calculate opening balance
        opening_balance = first_balance - first_credit + first_debit
        print(f"Calculated Opening Balance: ₹{opening_balance:,.2f}")
        
        # Extract summary
        summary = excel_data['Summary']
        print(f"\n📊 SUMMARY:")
        print("-" * 30)
        for index, row in summary.iterrows():
            print(f"{row.iloc[0]}: {row.iloc[1]} | {row.iloc[2]} | {row.iloc[3]}")
    
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    extract_excel_details()