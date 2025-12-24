#!/usr/bin/env python3
"""
Create the final, properly formatted transactions CSV for GnuCash import
"""

from qb_parser import QuickBooksParser
import csv
from decimal import Decimal

def create_final_transactions():
    """Create corrected transactions CSV with proper accounting logic"""
    
    # Parse the QB file with fixed parser
    parser = QuickBooksParser()
    qb_accounts, qb_transactions = parser.parse_file('/media/chris/USB321FD/accounts export.CSV')
    
    output_file = '/media/chris/USB321FD/gnucash_transactions_final.csv'
    
    print(f"Processing {len(qb_transactions)} transactions...")
    
    # Enhanced account mapping
    account_mappings = {
        # Assets
        'us bank': 'Assets:US Bank',
        'pnc bank': 'Assets:PNC Bank',
        'house': 'Assets:House',
        
        # Liabilities  
        'aaa visa signature': 'Liabilities:AAA Visa Signature',
        'comenity cap': 'Liabilities:AAA Visa Signature',
        
        # Income
        'distribution from sep': 'Income:Distribution From SEP',
        'interest income': 'Income:Interest Income', 
        'social security': 'Income:Social Security',
        'tours': 'Income:Tours',
        
        # Expenses - Automobile
        'gasoline': 'Expenses:Automobile:Gasoline',
        'auto insurance': 'Expenses:Automobile:Auto Insurance',
        'auto use tax': 'Expenses:Automobile:Auto Use Tax',
        'license': 'Expenses:Automobile:License and Registration',
        
        # Expenses - House
        'groceries': 'Expenses:House:Groceries',
        'house insurance': 'Expenses:House:House Insurance',
        'umbrella insurance': 'Expenses:House:Umbrella Insurance',
        'landscaping': 'Expenses:House:Landscaping',
        'supplies': 'Expenses:House:Supplies',
        'tools': 'Expenses:House:Tools',
        
        # Expenses - Utilities
        'electricity': 'Expenses:Utilities:Electricity',
        'garbage collection': 'Expenses:Utilities:Garbage Collection',
        'gas': 'Expenses:Utilities:Gas',
        'sewer': 'Expenses:Utilities:Sewer',
        'telephone': 'Expenses:Utilities:Telephone Internet TV',
        'internet': 'Expenses:Utilities:Telephone Internet TV',
        'mobile phone': 'Expenses:Utilities:Mobile Phone',
        'water': 'Expenses:Utilities:Water',
        
        # Expenses - Medical
        'doctors': 'Expenses:Medical:Doctors',
        'dentists': 'Expenses:Medical:Dentists',
        'prescriptions': 'Expenses:Medical:Prescriptions & OTC Drugs',
        'health insurance': 'Expenses:Medical:Health Insurance',
        
        # Expenses - Personal
        'entertainment': 'Expenses:Personal:Entertainment',
        'eating': 'Expenses:Personal:Eating Out',
        'dining': 'Expenses:Personal:Eating Out',
        'haircuts': 'Expenses:Personal:Haircuts',
        'allowance': 'Expenses:Personal:Allowance',
        
        # Expenses - Vacations
        'hotels': 'Expenses:Vacations:Hotels',
        'food': 'Expenses:Vacations:Food',
        'transportation': 'Expenses:Vacations:Transportation'
    }
    
    def map_account(qb_account_name):
        """Map QB account name to GnuCash account name"""
        if not qb_account_name:
            return 'Imbalance-USD'
        
        name_lower = qb_account_name.lower()
        
        # Direct mapping
        for qb_key, gnu_name in account_mappings.items():
            if qb_key in name_lower:
                return gnu_name
        
        # Pattern-based fallback
        if any(term in name_lower for term in ['bank', 'checking', 'savings']):
            return 'Assets:US Bank'
        elif any(term in name_lower for term in ['credit', 'visa', 'card']):
            return 'Liabilities:AAA Visa Signature'
        elif any(term in name_lower for term in ['income', 'salary']):
            return 'Income:Other Income'
        elif any(term in name_lower for term in ['meijer', 'kroger', 'walmart', 'aldi', 'trader']):
            return 'Expenses:House:Groceries'
        elif any(term in name_lower for term in ['marathon', 'shell', 'bp', 'gas']):
            return 'Expenses:Automobile:Gasoline'
        else:
            return 'Expenses:Miscellaneous'
    
    # Create transactions with proper double-entry logic
    with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['Date', 'Description', 'Account', 'Transfer', 'Debit', 'Credit'])
        
        processed_count = 0
        
        for trans in qb_transactions:
            # Skip invalid transactions
            if not trans.date or (trans.debit == 0 and trans.credit == 0):
                continue
            
            # Create description
            description_parts = []
            if trans.memo:
                description_parts.append(trans.memo)
            if trans.name and trans.name != trans.memo:
                description_parts.append(trans.name)
            if trans.check_num:
                description_parts.append(f"Check #{trans.check_num}")
            
            description = " - ".join(description_parts) if description_parts else trans.trans_type
            
            # Map accounts
            account_name = map_account(trans.account)
            split_account_name = map_account(trans.split_account)
            
            # Convert QB transaction to proper double-entry format
            # Each QB transaction represents movement between two accounts
            # We need to create two entries: one debit, one credit
            
            amount = trans.debit if trans.debit > 0 else trans.credit
            if amount == 0:
                continue  # Skip zero transactions
                
            # For double-entry accounting:
            # - Every transaction needs exactly one debit and one credit of equal amounts
            # - QB debit means this account increased, so it gets the debit entry
            # - QB credit means this account decreased, so it gets the credit entry
            
            if trans.debit > 0:
                # This account increased (got debited in QB terms)
                # Create debit entry for this account
                writer.writerow([
                    trans.date,
                    description,
                    account_name,  # Account being debited
                    split_account_name,  # Balancing account
                    str(trans.debit),  # Debit amount
                    ''  # No credit
                ])
                
                # Create corresponding credit entry for the other account
                writer.writerow([
                    trans.date,
                    description,  
                    split_account_name,  # Account being credited
                    account_name,  # Balancing account
                    '',  # No debit
                    str(trans.debit)  # Credit amount (same as debit)
                ])
                
            elif trans.credit > 0:
                # This account decreased (got credited in QB terms)
                # Create credit entry for this account
                writer.writerow([
                    trans.date,
                    description,
                    account_name,  # Account being credited  
                    split_account_name,  # Balancing account
                    '',  # No debit
                    str(trans.credit)  # Credit amount
                ])
                
                # Create corresponding debit entry for the other account
                writer.writerow([
                    trans.date,
                    description,
                    split_account_name,  # Account being debited
                    account_name,  # Balancing account  
                    str(trans.credit),  # Debit amount (same as credit)
                    ''  # No credit
                ])
            
            processed_count += 1
    
    print(f"✅ Created final transactions file with {processed_count} transactions")
    print(f"✅ File: {output_file}")
    
    # Show a sample of the output
    print("\\nFirst 10 transactions:")
    with open(output_file, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        for i, row in enumerate(reader):
            if i >= 11:  # Header + 10 rows
                break
            print(f"  {row}")

if __name__ == "__main__":
    create_final_transactions()