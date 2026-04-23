#!/usr/bin/env python3
"""
Script to analyze the Excel file structure and show its contents
"""
import pandas as pd
import sys
import os

def analyze_excel_file():
    """Analyze the Excel file and show its structure"""
    excel_file = "HDFC_Transactions_Jothimalar_2022_2026.xlsx"
    
    if not os.path.exists(excel_file):
        print(f"Error: {excel_file} not found!")
        return
    
    try:
        # Read all sheets
        excel_data = pd.read_excel(excel_file, sheet_name=None)
        
        print("=" * 60)
        print(f"EXCEL FILE ANALYSIS: {excel_file}")
        print("=" * 60)
        
        for sheet_name, df in excel_data.items():
            print(f"\n📊 SHEET: {sheet_name}")
            print("-" * 40)
            print(f"Rows: {len(df)}")
            print(f"Columns: {len(df.columns)}")
            print(f"Column Names: {list(df.columns)}")
            
            print(f"\nFirst 5 rows:")
            print(df.head().to_string())
            
            print(f"\nData Types:")
            print(df.dtypes.to_string())
            
            print("\n" + "=" * 60)
    
    except Exception as e:
        print(f"Error reading Excel file: {e}")

if __name__ == "__main__":
    analyze_excel_file()