#!/usr/bin/env python3
"""
Debug why we're losing 212 transactions in the conversion
"""

from qb_parser import QuickBooksParser
import csv

def debug_missing_transactions():
    """Find out why transactions are being filtered out"""
    
    # Parse QB data
    parser = QuickBooksParser()
    qb_accounts, qb_transactions = parser.parse_file('/media/chris/USB321FD/accounts export.CSV')
    
    print("=== DEBUGGING MISSING TRANSACTIONS ===")
    print(f"Total QB transactions parsed: {len(qb_transactions)}")
    print()
    
    # Analyze what gets filtered out
    filtered_out = {
        'no_date': 0,
        'zero_amounts': 0,
        'void_transactions': 0,
        'processing_errors': 0,
        'other': 0
    }
    
    processed_count = 0
    sample_filtered = []
    
    for i, trans in enumerate(qb_transactions):
        should_process = True
        filter_reason = None
        
        # Check our filtering criteria
        if not trans.date:
            should_process = False
            filter_reason = 'no_date'
            filtered_out['no_date'] += 1
        elif trans.debit == 0 and trans.credit == 0:
            should_process = False
            filter_reason = 'zero_amounts' 
            filtered_out['zero_amounts'] += 1
        elif 'void' in trans.memo.lower() or 'void' in trans.name.lower():
            should_process = False
            filter_reason = 'void_transactions'
            filtered_out['void_transactions'] += 1
        
        if should_process:
            processed_count += 1
        else:
            # Collect samples of filtered transactions
            if len(sample_filtered) < 10:
                sample_filtered.append({
                    'index': i,
                    'reason': filter_reason,
                    'trans': trans
                })
    
    print("FILTERING ANALYSIS:")
    print("-" * 40)
    print(f"Transactions that should be processed: {processed_count}")
    print(f"Transactions filtered out: {len(qb_transactions) - processed_count}")
    print()
    print("Breakdown of filtered transactions:")
    for reason, count in filtered_out.items():
        if count > 0:
            print(f"  {reason}: {count}")
    
    print()
    print("SAMPLE FILTERED TRANSACTIONS:")
    print("-" * 60)
    for sample in sample_filtered:
        trans = sample['trans']
        print(f"Index {sample['index']} - Reason: {sample['reason']}")
        print(f"  Date: '{trans.date}'")
        print(f"  Type: '{trans.trans_type}'")
        print(f"  Memo: '{trans.memo}'")
        print(f"  Name: '{trans.name}'")
        print(f"  Debit: {trans.debit}, Credit: {trans.credit}")
        print(f"  Account: '{trans.account}'")
        print(f"  Split: '{trans.split_account}'")
        print()
    
    # Check for duplicates or other issues
    print("DUPLICATE DETECTION:")
    print("-" * 30)
    
    # Look for potential duplicates
    seen_transactions = set()
    duplicates = 0
    
    for trans in qb_transactions:
        if trans.date and (trans.debit > 0 or trans.credit > 0):
            trans_key = f"{trans.date}:{trans.debit}:{trans.credit}:{trans.memo}"
            if trans_key in seen_transactions:
                duplicates += 1
            else:
                seen_transactions.add(trans_key)
    
    print(f"Potential duplicates found: {duplicates}")
    
    # Let's also check what transaction types we have
    print()
    print("TRANSACTION TYPE BREAKDOWN:")
    print("-" * 35)
    
    type_counts = {}
    for trans in qb_transactions:
        trans_type = trans.trans_type if trans.trans_type else 'EMPTY'
        type_counts[trans_type] = type_counts.get(trans_type, 0) + 1
    
    for trans_type, count in sorted(type_counts.items()):
        print(f"  {trans_type}: {count}")
    
    print()
    print("POSSIBLE ISSUES:")
    print("-" * 20)
    
    expected_output = processed_count
    actual_output = 475  # From our verification
    
    if expected_output != actual_output:
        print(f"❌ Logic error: Expected {expected_output} but got {actual_output}")
        print(f"   Additional filtering happening in conversion logic")
    else:
        print(f"✅ Filtering logic matches expected output")
    
    # Check for specific transaction types that might be getting lost
    print()
    print("CHECKING FOR LOST TRANSACTION TYPES:")
    print("-" * 45)
    
    for trans_type, count in sorted(type_counts.items()):
        if trans_type in ['Transfer', 'Credit Card Charge', 'Credit Card Credit']:
            print(f"⚠️  {trans_type}: {count} transactions")
            print(f"   These might need special handling")

if __name__ == "__main__":
    debug_missing_transactions()