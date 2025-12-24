#!/usr/bin/env python3
"""
Create GnuCash Account Import CSV from QuickBooks Account Structure
Based on GnuCash's exact account tree export format
"""

import csv

def create_gnucash_accounts_csv():
    """Create GnuCash-compatible account import CSV"""
    
    # GnuCash account CSV format: Type,Full Account Name,Account Name,Account Code,Description,Account Color,Notes,Symbol,Namespace,Hidden,Tax Info,Placeholder
    
    accounts = []
    
    # Root accounts (placeholders)
    accounts.append(['ASSET', 'Assets', 'Assets', '1000', 'Assets', '', '', 'USD', 'CURRENCY', 'F', 'F', 'T'])
    accounts.append(['LIABILITY', 'Liabilities', 'Liabilities', '2000', 'Liabilities', '', '', 'USD', 'CURRENCY', 'F', 'F', 'T'])
    accounts.append(['EQUITY', 'Equity', 'Equity', '3000', 'Equity', '', '', 'USD', 'CURRENCY', 'F', 'F', 'T'])
    accounts.append(['INCOME', 'Income', 'Income', '4000', 'Income', '', '', 'USD', 'CURRENCY', 'F', 'F', 'T'])
    accounts.append(['EXPENSE', 'Expenses', 'Expenses', '6000', 'Expenses', '', '', 'USD', 'CURRENCY', 'F', 'F', 'T'])
    
    # Assets
    accounts.append(['BANK', 'Assets:US Bank', 'US Bank', '1010', 'US Bank Checking/Savings', '', '', 'USD', 'CURRENCY', 'F', 'F', 'F'])
    accounts.append(['BANK', 'Assets:PNC Bank', 'PNC Bank', '1020', 'PNC Bank Checking', '', '', 'USD', 'CURRENCY', 'F', 'F', 'F'])
    accounts.append(['ASSET', 'Assets:House', 'House', '1500', 'House (779 Cindy Blair Way)', '', '', 'USD', 'CURRENCY', 'F', 'F', 'F'])
    
    # Liabilities
    accounts.append(['CREDIT', 'Liabilities:AAA Visa Signature', 'AAA Visa Signature', '2010', 'AAA Visa Signature/Comenity Cap', '', '', 'USD', 'CURRENCY', 'F', 'F', 'F'])
    
    # Equity
    accounts.append(['EQUITY', 'Equity:Funds Transfer', 'Funds Transfer', '3010', 'Funds Transfer from JTMc', '', '', 'USD', 'CURRENCY', 'F', 'F', 'F'])
    
    # Income
    accounts.append(['INCOME', 'Income:Interest Income', 'Interest Income', '4010', 'Interest Income', '', '', 'USD', 'CURRENCY', 'F', 'F', 'F'])
    accounts.append(['INCOME', 'Income:Social Security', 'Social Security', '4020', 'Social Security', '', '', 'USD', 'CURRENCY', 'F', 'F', 'F'])
    accounts.append(['INCOME', 'Income:Distribution From SEP', 'Distribution From SEP', '4030', 'Distribution From SEP', '', '', 'USD', 'CURRENCY', 'F', 'F', 'F'])
    
    # Expense categories
    expense_categories = [
        # Auto
        ('EXPENSE', 'Expenses:Auto', 'Auto', '6100', 'T'),
        ('EXPENSE', 'Expenses:Auto:Auto Insurance', 'Auto Insurance', '6110', 'F'),
        ('EXPENSE', 'Expenses:Auto:Gasoline', 'Gasoline', '6120', 'F'),
        ('EXPENSE', 'Expenses:Auto:License and Registration', 'License and Registration', '6130', 'F'),
        ('EXPENSE', 'Expenses:Auto:Auto Use Tax', 'Auto Use Tax', '6135', 'F'),
        ('EXPENSE', 'Expenses:Auto:Repairs & Maintenance', 'Repairs & Maintenance', '6140', 'F'),
        
        # Clothing
        ('EXPENSE', 'Expenses:Clothing', 'Clothing', '6200', 'F'),
        
        # Computer
        ('EXPENSE', 'Expenses:Computer', 'Computer', '6300', 'T'),
        ('EXPENSE', 'Expenses:Computer:Computer Expenses', 'Computer Expenses', '6310', 'F'),
        ('EXPENSE', 'Expenses:Computer:Computer Repairs & Maintenance', 'Computer Repairs & Maintenance', '6320', 'F'),
        ('EXPENSE', 'Expenses:Computer:Office Supplies', 'Office Supplies', '6330', 'F'),
        
        # Contributions
        ('EXPENSE', 'Expenses:Contributions', 'Contributions', '6400', 'T'),
        ('EXPENSE', 'Expenses:Contributions:Donations (Tax Deductible)', 'Donations (Tax Deductible)', '6410', 'F'),
        ('EXPENSE', 'Expenses:Contributions:Gifts (Non-Tax Deductible)', 'Gifts (Non-Tax Deductible)', '6420', 'F'),
        ('EXPENSE', 'Expenses:Contributions:Dues & Memberships', 'Dues & Memberships', '6430', 'F'),
        
        # Health Insurance
        ('EXPENSE', 'Expenses:Health Insurance', 'Health Insurance', '6500', 'F'),
        
        # House
        ('EXPENSE', 'Expenses:House', 'House', '6600', 'T'),
        ('EXPENSE', 'Expenses:House:Groceries', 'Groceries', '6610', 'F'),
        ('EXPENSE', 'Expenses:House:House Insurance', 'House Insurance', '6620', 'F'),
        ('EXPENSE', 'Expenses:House:Umbrella Insurance', 'Umbrella Insurance', '6625', 'F'),
        ('EXPENSE', 'Expenses:House:Landscaping', 'Landscaping', '6630', 'F'),
        ('EXPENSE', 'Expenses:House:Repairs & Maintenance', 'Repairs & Maintenance', '6640', 'F'),
        ('EXPENSE', 'Expenses:House:Supplies', 'Supplies', '6650', 'F'),
        ('EXPENSE', 'Expenses:House:Tools', 'Tools', '6660', 'F'),
        
        # Interest Expense
        ('EXPENSE', 'Expenses:Interest Expense', 'Interest Expense', '6700', 'F'),
        
        # Medical
        ('EXPENSE', 'Expenses:Medical', 'Medical', '6800', 'T'),
        ('EXPENSE', 'Expenses:Medical:Dentists', 'Dentists', '6810', 'F'),
        ('EXPENSE', 'Expenses:Medical:Doctors', 'Doctors', '6820', 'F'),
        ('EXPENSE', 'Expenses:Medical:Lab Fees', 'Lab Fees', '6830', 'F'),
        ('EXPENSE', 'Expenses:Medical:Prescriptions & OTC Drugs', 'Prescriptions & OTC Drugs', '6840', 'F'),
        
        # Miscellaneous
        ('EXPENSE', 'Expenses:Miscellaneous', 'Miscellaneous', '6900', 'T'),
        ('EXPENSE', 'Expenses:Miscellaneous:Karen Weaving', 'Karen Weaving', '6910', 'F'),
        ('EXPENSE', 'Expenses:Miscellaneous:Jerry Hobby & Fitness', 'Jerry Hobby & Fitness', '6920', 'F'),
        
        # Personal
        ('EXPENSE', 'Expenses:Personal', 'Personal', '7000', 'T'),
        ('EXPENSE', 'Expenses:Personal:Allowance', 'Allowance', '7010', 'F'),
        ('EXPENSE', 'Expenses:Personal:Eating Out', 'Eating Out', '7020', 'F'),
        ('EXPENSE', 'Expenses:Personal:Entertainment', 'Entertainment', '7030', 'F'),
        ('EXPENSE', 'Expenses:Personal:Haircuts', 'Haircuts', '7040', 'F'),
        ('EXPENSE', 'Expenses:Personal:Personal Expenses', 'Personal Expenses', '7050', 'F'),
        
        # Professional Fees
        ('EXPENSE', 'Expenses:Professional Fees', 'Professional Fees', '7100', 'T'),
        ('EXPENSE', 'Expenses:Professional Fees:Accounting & Tax Preparation', 'Accounting & Tax Preparation', '7110', 'F'),
        
        # Utilities
        ('EXPENSE', 'Expenses:Utilities', 'Utilities', '7200', 'T'),
        ('EXPENSE', 'Expenses:Utilities:Electricity', 'Electricity', '7210', 'F'),
        ('EXPENSE', 'Expenses:Utilities:Garbage Collection', 'Garbage Collection', '7220', 'F'),
        ('EXPENSE', 'Expenses:Utilities:Gas', 'Gas', '7230', 'F'),
        ('EXPENSE', 'Expenses:Utilities:Sewer', 'Sewer', '7240', 'F'),
        ('EXPENSE', 'Expenses:Utilities:Telephone Internet TV', 'Telephone Internet TV', '7250', 'F'),
        ('EXPENSE', 'Expenses:Utilities:Mobile Phone', 'Mobile Phone', '7260', 'F'),
        ('EXPENSE', 'Expenses:Utilities:Water', 'Water', '7270', 'F'),
        
        # Vacations
        ('EXPENSE', 'Expenses:Vacations', 'Vacations', '7300', 'T'),
        ('EXPENSE', 'Expenses:Vacations:Food', 'Food', '7310', 'F'),
        ('EXPENSE', 'Expenses:Vacations:Hotels', 'Hotels', '7320', 'F'),
        ('EXPENSE', 'Expenses:Vacations:Miscellaneous', 'Miscellaneous', '7330', 'F'),
        ('EXPENSE', 'Expenses:Vacations:Tours', 'Tours', '7340', 'F'),
        ('EXPENSE', 'Expenses:Vacations:Transportation', 'Transportation', '7350', 'F'),
        
        # Reconciliation
        ('EXPENSE', 'Expenses:Reconciliation Discrepancies', 'Reconciliation Discrepancies', '7900', 'F'),
    ]
    
    # Add expense accounts
    for acc_type, full_name, short_name, code, placeholder in expense_categories:
        accounts.append([acc_type, full_name, short_name, code, short_name, '', '', 'USD', 'CURRENCY', 'F', 'F', placeholder])
    
    return accounts

def write_gnucash_accounts_csv(accounts, filename):
    """Write accounts to GnuCash-compatible CSV file"""
    
    with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        
        # Write header
        header = ['Type', 'Full Account Name', 'Account Name', 'Account Code', 'Description', 
                 'Account Color', 'Notes', 'Symbol', 'Namespace', 'Hidden', 'Tax Info', 'Placeholder']
        writer.writerow(header)
        
        # Write accounts
        for account in accounts:
            writer.writerow(account)

if __name__ == "__main__":
    accounts = create_gnucash_accounts_csv()
    output_file = "/media/chris/USB321FD/gnucash_accounts_import.csv"
    
    write_gnucash_accounts_csv(accounts, output_file)
    
    print(f"✓ Created GnuCash accounts import file: {output_file}")
    print(f"✓ {len(accounts)} accounts created")
    print("\nTo import into GnuCash:")
    print("1. Open GnuCash")
    print("2. Create a new file")
    print("3. File → Import → Import Accounts from CSV")
    print("4. Select gnucash_accounts_import.csv")
    print("5. Then import your transactions using gnucash_import.csv")