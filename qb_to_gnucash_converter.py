#!/usr/bin/env python3
"""
QuickBooks to GNU Cash CSV Converter
Converts QuickBooks register export to GNU Cash importable format
"""

import csv
import re
from datetime import datetime
from decimal import Decimal, InvalidOperation

def clean_amount(amount_str):
    """Clean and convert amount string to decimal"""
    if not amount_str or amount_str.strip() == '':
        return Decimal('0')
    
    # Remove any non-numeric characters except decimal point and minus
    cleaned = re.sub(r'[^\d.-]', '', amount_str.strip())
    
    try:
        return Decimal(cleaned) if cleaned else Decimal('0')
    except InvalidOperation:
        return Decimal('0')

def clean_account_name(account):
    """Clean account name for GNU Cash compatibility"""
    if not account:
        return ""
    
    # Remove account numbers and bullet characters
    cleaned = re.sub(r'^\d+\s*[•·]\s*', '', account.strip())
    # Replace problematic characters
    cleaned = cleaned.replace('/', '-').replace('\\', '-')
    
    return cleaned

def parse_date(date_str):
    """Parse QuickBooks date format"""
    if not date_str or date_str.strip() == '':
        return ""
    
    try:
        # QB exports in M/D/YYYY format
        date_obj = datetime.strptime(date_str.strip(), '%m/%d/%Y')
        return date_obj.strftime('%m/%d/%Y')  # Keep same format for GNU Cash
    except ValueError:
        return date_str  # Return as-is if parsing fails

def convert_qb_to_gnucash(input_file, output_file):
    """Convert QuickBooks CSV to GNU Cash format"""
    
    gnucash_transactions = []
    current_account = ""
    
    # Try different encodings for QuickBooks exports
    encodings = ['cp1252', 'latin-1', 'iso-8859-1', 'utf-8']
    csvfile = None
    
    for encoding in encodings:
        try:
            csvfile = open(input_file, 'r', encoding=encoding)
            break
        except UnicodeDecodeError:
            if csvfile:
                csvfile.close()
            continue
    
    if not csvfile:
        raise Exception("Unable to read file with any supported encoding")
    
    try:
        reader = csv.reader(csvfile)
        
        for row in reader:
            if len(row) < 12:
                continue
                
            # Skip header row
            if row[0] == "Type":
                continue
                
            # Check if this is an account header row (account name only, no other data)
            if row[0] and not row[1] and ('•' in row[0] or '·' in row[0] or '�' in row[0]):
                current_account = clean_account_name(row[0])
                continue
            
            # Skip total rows and empty rows
            if (not row[1] or 
                row[0].startswith('Total ') or 
                row[0] == '' and row[1] == ''):
                continue
            
            # Extract transaction data
            trans_type = row[0].strip() if row[0] else ""
            date = parse_date(row[1])
            check_num = row[2].strip() if row[2] else ""
            name = row[4].strip() if row[4] else ""
            memo = row[5].strip() if row[5] else ""
            account = clean_account_name(row[6]) if row[6] else current_account
            split_account = clean_account_name(row[8]) if row[8] else ""
            debit = clean_amount(row[9])
            credit = clean_amount(row[10])
            
            # Skip zero-amount transactions
            if debit == 0 and credit == 0:
                continue
            
            # Create description
            description = memo
            if name and name != memo:
                description = f"{name} - {memo}" if memo else name
            if check_num:
                description = f"#{check_num} {description}" if description else f"Check #{check_num}"
            
            # Determine amount and type
            if debit > 0:
                amount = debit
                from_account = split_account if split_account else "Imbalance"
                to_account = account
            else:
                amount = credit
                from_account = account
                to_account = split_account if split_account else "Imbalance"
            
            # Create GNU Cash transaction entry
            gnucash_transactions.append({
                'Date': date,
                'Description': description,
                'Account': from_account,
                'Transfer': to_account,
                'Debit': str(amount) if debit > 0 else "",
                'Credit': str(amount) if credit > 0 else ""
            })
    
    finally:
        if csvfile:
            csvfile.close()
    
    # Write GNU Cash compatible CSV
    with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['Date', 'Description', 'Account', 'Transfer', 'Debit', 'Credit']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        writer.writeheader()
        for transaction in gnucash_transactions:
            writer.writerow(transaction)
    
    return len(gnucash_transactions)

if __name__ == "__main__":
    input_file = "/media/chris/USB321FD/accounts export.CSV"
    output_file = "/media/chris/USB321FD/gnucash_import.csv"
    
    print("Converting QuickBooks export to GNU Cash format...")
    count = convert_qb_to_gnucash(input_file, output_file)
    print(f"✓ Converted {count} transactions")
    print(f"✓ Output saved to: {output_file}")
    print("\nNext steps:")
    print("1. Open GNU Cash")
    print("2. Go to File → Import → Import Transactions from CSV")
    print("3. Select the generated gnucash_import.csv file")
    print("4. Map the columns and review account matching")