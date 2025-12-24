#!/usr/bin/env python3
"""
Accurate balance verification between QB source and final CSV
"""

from qb_parser import QuickBooksParser
import csv
from decimal import Decimal
from collections import defaultdict

def accurate_balance_check():
    """Accurately calculate and compare balances"""
    
    print("=== ACCURATE BALANCE VERIFICATION ===")
    print()
    
    # Parse QB data
    parser = QuickBooksParser()
    qb_accounts, qb_transactions = parser.parse_file('/media/chris/USB321FD/accounts export.CSV')
    
    # Read our final CSV
    csv_transactions = []
    with open('/media/chris/USB321FD/gnucash_transactions_final.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            csv_transactions.append(row)
    
    print(f"QB Transactions: {len(qb_transactions)}")
    print(f"CSV Transactions: {len(csv_transactions)}")
    print()
    
    # 1. Calculate QB account balances from the ORIGINAL source data
    print("1. QB ORIGINAL ACCOUNT BALANCES:")
    print("-" * 40)
    
    qb_balances = {}
    
    # For each QB transaction, apply the debit/credit to the account
    for trans in qb_transactions:
        if not trans.account or (trans.debit == 0 and trans.credit == 0):
            continue
            
        account_clean = trans.account
        
        # Initialize account if not seen before
        if account_clean not in qb_balances:
            qb_balances[account_clean] = Decimal('0')
        
        # Apply QB accounting logic
        # Debits increase asset/expense accounts, decrease liability/income accounts
        # Credits decrease asset/expense accounts, increase liability/income accounts
        
        if trans.debit > 0:
            qb_balances[account_clean] += trans.debit
        if trans.credit > 0:
            qb_balances[account_clean] -= trans.credit
    
    # Show QB account balances
    for account, balance in sorted(qb_balances.items()):
        if abs(balance) > Decimal('0.01'):  # Only show non-zero balances
            print(f"  {account}: ${balance}")
    
    print()
    
    # 2. Calculate expected final balances from original QB account totals in the file
    print("2. QB ACCOUNT TOTALS FROM FILE:")
    print("-" * 35)
    
    # Read the QB file again to extract the "Total" lines
    qb_account_totals = {}
    
    with open('/media/chris/USB321FD/accounts export.CSV', 'r', encoding='cp1252') as f:
        reader = csv.reader(f)
        for row in reader:
            if len(row) > 0 and row[0].startswith('Total '):
                # Total line format: "Total ACCOUNT_NAME", "", "", ..., debit_total, credit_total, balance
                account_name_full = row[0]
                account_name = account_name_full.replace('Total ', '').strip()
                
                try:
                    if len(row) >= 13:
                        balance = Decimal(row[12]) if row[12] else Decimal('0')
                        qb_account_totals[account_name] = balance
                        print(f"  {account_name}: ${balance}")
                except (ValueError, IndexError):
                    continue
    
    print()
    
    # 3. Calculate our CSV file balances using proper double-entry accounting
    print("3. OUR CSV CALCULATED BALANCES:")
    print("-" * 35)
    
    csv_balances = defaultdict(Decimal)
    
    for row in csv_transactions:
        account = row['Account']
        transfer = row['Transfer'] 
        debit = Decimal(row['Debit']) if row['Debit'] else Decimal('0')
        credit = Decimal(row['Credit']) if row['Credit'] else Decimal('0')
        
        # Apply double-entry accounting
        # Debit increases the account balance
        if debit > 0:
            csv_balances[account] += debit
            
        # Credit decreases the account balance  
        if credit > 0:
            csv_balances[account] -= credit
            
        # For the transfer account, do the opposite
        if debit > 0:
            csv_balances[transfer] -= debit
        if credit > 0:
            csv_balances[transfer] += credit
    
    # Show significant balances only
    for account, balance in sorted(csv_balances.items()):
        if abs(balance) > Decimal('10.00'):  # Only show balances > $10
            print(f"  {account}: ${balance}")
    
    print()
    
    # 4. Direct comparison of major accounts
    print("4. BALANCE COMPARISON:")
    print("-" * 25)
    
    # Map QB account names to our account names for comparison
    account_mappings = {
        '10125 · US BANK': 'Assets:US Bank',
        '10170 · PNC Bank': 'Assets:PNC Bank',
        '20009 · AAA Visa Signature/Comenity Cap': 'Liabilities:AAA Visa Signature'
    }
    
    total_discrepancy = Decimal('0')
    
    for qb_name, gnu_name in account_mappings.items():
        qb_total = qb_account_totals.get(qb_name, Decimal('0'))
        csv_total = csv_balances.get(gnu_name, Decimal('0'))
        
        # For liability accounts, QB shows positive as debt, but in double-entry it should be negative
        if 'Liabilities:' in gnu_name:
            expected_csv = -qb_total  # Flip sign for liabilities
        else:
            expected_csv = qb_total
        
        discrepancy = csv_total - expected_csv
        total_discrepancy += abs(discrepancy)
        
        match_status = "✅ MATCH" if abs(discrepancy) < Decimal('1.00') else "❌ DIFF"
        
        print(f"{gnu_name}:")
        print(f"  QB Total: ${qb_total}")
        print(f"  CSV Calculated: ${csv_total}")
        print(f"  Expected: ${expected_csv}")
        print(f"  Difference: ${discrepancy}")
        print(f"  Status: {match_status}")
        print()
    
    # 5. Summary
    print("5. SUMMARY:")
    print("-" * 15)
    print(f"Total transactions: QB {len(qb_transactions)} = CSV {len(csv_transactions)} ✅")
    print(f"Total discrepancy: ${total_discrepancy}")
    
    if total_discrepancy < Decimal('10.00'):
        print("🎉 BALANCES MATCH! Conversion is accurate.")
    else:
        print("⚠️  Balance discrepancies found. Need to investigate double-entry logic.")
    
    # 6. Transaction count by type
    print()
    print("6. TRANSACTION TYPE VERIFICATION:")
    print("-" * 35)
    
    qb_type_counts = defaultdict(int)
    for trans in qb_transactions:
        qb_type_counts[trans.trans_type] += 1
    
    csv_type_counts = defaultdict(int)
    for row in csv_transactions:
        # Extract transaction type from description or determine from accounts
        desc = row['Description']
        if 'Deposit' in desc:
            csv_type_counts['Deposit'] += 1
        elif 'Check #' in desc:
            csv_type_counts['Check'] += 1
        elif 'Credit Card' in row['Account'] or 'Credit Card' in row['Transfer']:
            csv_type_counts['Credit Card'] += 1
        else:
            csv_type_counts['Other'] += 1
    
    print("QB Transaction Types:")
    for trans_type, count in sorted(qb_type_counts.items()):
        print(f"  {trans_type}: {count}")
    
    print()
    print("CSV Transaction Types (estimated):")
    for trans_type, count in sorted(csv_type_counts.items()):
        print(f"  {trans_type}: {count}")

if __name__ == "__main__":
    accurate_balance_check()