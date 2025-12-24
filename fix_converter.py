#!/usr/bin/env python3
"""
Quick fix for QB to GnuCash transaction conversion
Creates a properly formatted transaction file ready for import
"""

import csv
from qb_parser import QuickBooksParser

def create_corrected_transactions():
    """Create a corrected transaction file"""
    
    parser = QuickBooksParser()
    qb_accounts, qb_transactions = parser.parse_file("/media/chris/USB321FD/accounts export.CSV")
    
    output_file = "/media/chris/USB321FD/gnucash_transactions_corrected.csv"
    
    with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        
        # Write header
        writer.writerow(['Date', 'Description', 'Account', 'Transfer', 'Debit', 'Credit'])
        
        for trans in qb_transactions:
            if not trans.date or (trans.debit == 0 and trans.credit == 0):
                continue
            
            # Clean up account names
            account = trans.account if trans.account else "Assets:Bank Account"
            transfer = trans.split_account if trans.split_account else "Expenses:Miscellaneous"
            
            # Simple account name mapping
            account_map = {
                'Us Bank': 'Assets:US Bank',
                'Pnc Bank': 'Assets:PNC Bank', 
                'Aaa Visa Signature-Comenity Cap': 'Liabilities:Credit Card',
                'Interest Income': 'Income:Interest',
                'Social Security': 'Income:Social Security',
                'Distribution From Sep': 'Income:Retirement'
            }
            
            # Apply mappings
            for old_name, new_name in account_map.items():
                if old_name.lower() in account.lower():
                    account = new_name
                if old_name.lower() in transfer.lower():
                    transfer = new_name
            
            # Create transaction row
            if trans.debit > 0:
                writer.writerow([
                    trans.date,
                    trans.get_description(),
                    account,
                    transfer,
                    str(trans.debit),
                    ""
                ])
            elif trans.credit > 0:
                writer.writerow([
                    trans.date,
                    trans.get_description(), 
                    account,
                    transfer,
                    "",
                    str(trans.credit)
                ])
    
    print(f"✓ Created corrected transaction file: {output_file}")
    print("This file should be ready for GnuCash import")

if __name__ == "__main__":
    create_corrected_transactions()