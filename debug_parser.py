#!/usr/bin/env python3
"""
Debug the QB parser to understand column mapping issues
"""

from qb_parser import QuickBooksParser
import csv

def debug_qb_parsing():
    """Debug QuickBooks CSV parsing to find column alignment issues"""
    
    file_path = '/media/chris/USB321FD/accounts export.CSV'
    
    print("=== DEBUGGING QB CSV STRUCTURE ===")
    print()
    
    # First, examine raw CSV structure
    print("1. RAW CSV STRUCTURE:")
    print("-" * 40)
    
    with open(file_path, 'r', encoding='cp1252') as f:
        reader = csv.reader(f)
        for i, row in enumerate(reader):
            if i >= 5:  # Show first 5 rows
                break
            print(f"Row {i}: {len(row)} columns")
            for j, cell in enumerate(row):
                print(f"  [{j}]: '{cell}'")
            print()
    
    # Now test our parser
    print("2. PARSER OUTPUT:")
    print("-" * 40)
    
    parser = QuickBooksParser()
    qb_accounts, qb_transactions = parser.parse_file(file_path)
    
    print(f"Total transactions parsed: {len(qb_transactions)}")
    print()
    
    # Show first few transactions in detail
    print("First 5 parsed transactions:")
    for i, trans in enumerate(qb_transactions[:5]):
        print(f"Transaction {i+1}:")
        print(f"  trans_type: '{trans.trans_type}'")
        print(f"  date: '{trans.date}'")
        print(f"  check_num: '{trans.check_num}'")
        print(f"  name: '{trans.name}'")
        print(f"  memo: '{trans.memo}'")
        print(f"  account: '{trans.account}'")
        print(f"  split_account: '{trans.split_account}'")
        print(f"  debit: {trans.debit}")
        print(f"  credit: {trans.credit}")
        print()
    
    # Check what happens in CSV generation
    print("3. CSV GENERATION DEBUG:")
    print("-" * 40)
    
    # Manually create what our CSV generator should output
    for i, trans in enumerate(qb_transactions[:3]):
        if trans.debit > 0:
            csv_row = [trans.date, trans.get_description(), trans.account, trans.split_account, str(trans.debit), '']
        else:
            csv_row = [trans.date, trans.get_description(), trans.account, trans.split_account, '', str(trans.credit)]
        
        print(f"Expected CSV row {i+1}: {csv_row}")
    
    print()

if __name__ == "__main__":
    debug_qb_parsing()