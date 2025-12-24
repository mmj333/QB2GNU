#!/usr/bin/env python3
"""
Create a corrected transactions CSV with proper account mapping
"""

from qb_parser import QuickBooksParser
import csv

def create_corrected_transactions():
    # Parse the QB file
    parser = QuickBooksParser()
    qb_accounts, qb_transactions = parser.parse_file('/media/chris/USB321FD/accounts export.CSV')
    
    output_file = '/media/chris/USB321FD/gnucash_transactions_corrected.csv'
    
    # Manual account mapping for better results
    account_map = {
        'us bank': 'Assets:US Bank',
        'pnc bank': 'Assets:PNC Bank', 
        'house': 'Assets:House',
        'aaa visa': 'Liabilities:AAA Visa Signature',
        'interest income': 'Income:Interest Income',
        'social security': 'Income:Social Security',
        'distribution from sep': 'Income:Distribution From SEP',
        'electricity': 'Expenses:Utilities:Electricity',
        'gasoline': 'Expenses:Automobile:Gasoline',
        'groceries': 'Expenses:House:Groceries',
        'medical': 'Expenses:Medical:Medical Expenses',
        'auto insurance': 'Expenses:Automobile:Auto Insurance',
        'tours': 'Expenses:Vacations:Tours',
        'mobile phone': 'Expenses:Utilities:Mobile Phone',
        'garbage collection': 'Expenses:Utilities:Garbage Collection'
    }
    
    def map_account(qb_name):
        if not qb_name:
            return 'Imbalance-USD'
        
        name_lower = qb_name.lower()
        
        # Direct mapping
        for qb_key, gnu_name in account_map.items():
            if qb_key in name_lower:
                return gnu_name
        
        # Fallback categorization
        if any(x in name_lower for x in ['bank', 'checking', 'savings']):
            return 'Assets:US Bank'
        elif any(x in name_lower for x in ['credit', 'visa']):
            return 'Liabilities:AAA Visa Signature'
        elif any(x in name_lower for x in ['income', 'salary', 'interest']):
            return 'Income:Other Income'
        else:
            return 'Expenses:Miscellaneous'
    
    # Create corrected transactions
    with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['Date', 'Description', 'Account', 'Transfer', 'Debit', 'Credit'])
        
        count = 0
        for trans in qb_transactions:
            if not trans.date or (trans.debit == 0 and trans.credit == 0):
                continue
            
            # Clean up the accounts
            from_account = map_account(trans.account)
            to_account = map_account(trans.split_account)
            
            # Create description
            desc_parts = []
            if trans.name: 
                desc_parts.append(trans.name)
            if trans.memo and trans.memo != trans.name: 
                desc_parts.append(trans.memo)
            if trans.check_num: 
                desc_parts.append(f'Check #{trans.check_num}')
            description = ' - '.join(desc_parts) if desc_parts else trans.trans_type
            
            if trans.debit > 0:
                writer.writerow([trans.date, description, from_account, to_account, str(trans.debit), ''])
            else:
                writer.writerow([trans.date, description, from_account, to_account, '', str(trans.credit)])
            
            count += 1
    
    print(f'✓ Created corrected transactions file with {count} transactions')
    print(f'✓ File: {output_file}')

if __name__ == "__main__":
    create_corrected_transactions()