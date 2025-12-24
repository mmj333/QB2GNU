#!/usr/bin/env python3
"""
Enhanced GnuCash File Generator
Creates properly formatted CSV files for GnuCash import
"""

import csv
import re
from datetime import datetime
from decimal import Decimal
from typing import List, Dict, Set, Tuple
from dataclasses import dataclass
from qb_parser import QBAccount, QBTransaction

@dataclass
class GnuCashAccount:
    """Represents a GnuCash account for CSV export"""
    account_type: str
    full_name: str
    short_name: str
    account_code: str
    description: str
    is_placeholder: bool = False
    parent_path: str = ""
    
    def to_csv_row(self) -> List[str]:
        """Convert to CSV row format"""
        return [
            self.account_type,
            self.full_name,
            self.short_name,
            self.account_code,
            self.description,
            '',  # Account Color
            '',  # Notes
            'USD',  # Symbol
            'CURRENCY',  # Namespace
            'F',  # Hidden
            'F',  # Tax Info
            'T' if self.is_placeholder else 'F'  # Placeholder
        ]

@dataclass
class GnuCashTransaction:
    """Represents a GnuCash transaction for CSV export"""
    date: str
    description: str
    account: str
    transfer_account: str
    amount: Decimal
    is_debit: bool
    
    def to_csv_row(self) -> List[str]:
        """Convert to CSV row format"""
        return [
            self.date,
            self.description,
            self.account,
            self.transfer_account,
            str(self.amount) if self.is_debit else '',
            str(self.amount) if not self.is_debit else ''
        ]

class GnuCashGenerator:
    """Enhanced generator for GnuCash import files"""
    
    def __init__(self):
        self.account_hierarchy = {}
        self.account_codes = {}
        self.duplicate_transactions = set()
        
        # Account type mappings
        self.account_type_map = {
            'bank': 'BANK',
            'cash': 'CASH', 
            'checking': 'BANK',
            'savings': 'BANK',
            'credit': 'CREDIT',
            'visa': 'CREDIT',
            'mastercard': 'CREDIT',
            'loan': 'LIABILITY',
            'mortgage': 'LIABILITY',
            'house': 'ASSET',
            'property': 'ASSET',
            'equipment': 'ASSET'
        }
        
        # Standard account code ranges
        self.code_ranges = {
            'ASSET': (1000, 1999),
            'LIABILITY': (2000, 2999), 
            'EQUITY': (3000, 3999),
            'INCOME': (4000, 4999),
            'EXPENSE': (6000, 7999)
        }
    
    def normalize_account_name(self, name: str) -> str:
        """Normalize account name for consistency"""
        if not name:
            return ""
        
        # Clean up common issues
        normalized = name.strip()
        
        # Remove extra whitespace
        normalized = re.sub(r'\s+', ' ', normalized)
        
        # Capitalize first letter of each word
        normalized = normalized.title()
        
        # Fix common abbreviations
        replacements = {
            'A/C': 'Account',
            'Acct': 'Account', 
            'Exp': 'Expenses',
            'Inc': 'Income',
            'Ins': 'Insurance',
            'Maint': 'Maintenance',
            'Misc': 'Miscellaneous',
            'Equip': 'Equipment',
            'Auto': 'Automobile',
            'Util': 'Utilities',
            'Med': 'Medical',
            'Prof': 'Professional'
        }
        
        for abbrev, full in replacements.items():
            normalized = re.sub(rf'\b{abbrev}\b', full, normalized, flags=re.IGNORECASE)
        
        return normalized
    
    def determine_account_type(self, qb_account: QBAccount) -> str:
        """Determine GnuCash account type from QB account"""
        name_lower = qb_account.clean_name.lower()
        
        # Check for specific type indicators in name
        for indicator, gnu_type in self.account_type_map.items():
            if indicator in name_lower:
                return gnu_type
        
        # Use QB categorization
        if qb_account.is_asset:
            # Determine specific asset type
            if any(term in name_lower for term in ['bank', 'checking', 'savings']):
                return 'BANK'
            elif 'cash' in name_lower:
                return 'CASH'
            else:
                return 'ASSET'
        elif qb_account.is_liability:
            if any(term in name_lower for term in ['credit', 'visa', 'master']):
                return 'CREDIT'
            else:
                return 'LIABILITY'
        elif qb_account.is_income:
            return 'INCOME'
        elif qb_account.is_expense:
            return 'EXPENSE'
        
        # Default fallback
        return 'EXPENSE'
    
    def generate_account_code(self, account_type: str, existing_codes: Set[str]) -> str:
        """Generate a unique account code"""
        start_code, end_code = self.code_ranges.get(account_type, (9000, 9999))
        
        # Find next available code
        for code in range(start_code, end_code + 1, 10):
            code_str = str(code)
            if code_str not in existing_codes:
                existing_codes.add(code_str)
                return code_str
        
        # Fallback to single increments if 10s are exhausted
        for code in range(start_code, end_code + 1):
            code_str = str(code)
            if code_str not in existing_codes:
                existing_codes.add(code_str)
                return code_str
        
        # Final fallback
        return str(start_code)
    
    def build_account_hierarchy(self, qb_accounts: Dict[str, QBAccount]) -> Dict[str, GnuCashAccount]:
        """Build organized account hierarchy for GnuCash"""
        gnu_accounts = {}
        existing_codes = set()
        
        # Group accounts by type
        grouped_accounts = {
            'ASSET': [],
            'LIABILITY': [],
            'EQUITY': [],
            'INCOME': [],
            'EXPENSE': []
        }
        
        for qb_account in qb_accounts.values():
            account_type = self.determine_account_type(qb_account)
            
            # Map specific types to general categories for grouping
            if account_type in ['BANK', 'CASH']:
                account_type = 'ASSET'
            elif account_type == 'CREDIT':
                account_type = 'LIABILITY'
            
            # Special handling for accounts that should be income
            name_lower = qb_account.clean_name.lower()
            if any(term in name_lower for term in ['tours', 'distribution', 'social security', 'interest income']):
                account_type = 'INCOME'
            
            if account_type in grouped_accounts:
                grouped_accounts[account_type].append(qb_account)
        
        # Create root accounts
        root_accounts = {
            'ASSET': ('Assets', '1000', 'Assets'),
            'LIABILITY': ('Liabilities', '2000', 'Liabilities'),
            'EQUITY': ('Equity', '3000', 'Equity'),
            'INCOME': ('Income', '4000', 'Income'),
            'EXPENSE': ('Expenses', '6000', 'Expenses')
        }
        
        for acc_type, (name, code, desc) in root_accounts.items():
            existing_codes.add(code)
            gnu_accounts[name] = GnuCashAccount(
                account_type=acc_type,
                full_name=name,
                short_name=name,
                account_code=code,
                description=desc,
                is_placeholder=True
            )
        
        # Create subcategory placeholders for expenses
        expense_categories = {
            'Automobile': '6100',
            'House': '6600', 
            'Medical': '6800',
            'Personal': '7000',
            'Utilities': '7200',
            'Vacations': '7300'
        }
        
        for category, code in expense_categories.items():
            existing_codes.add(code)
            full_name = f"Expenses:{category}"
            gnu_accounts[full_name] = GnuCashAccount(
                account_type='EXPENSE',
                full_name=full_name,
                short_name=category,
                account_code=code,
                description=category,
                is_placeholder=True,
                parent_path="Expenses"
            )
        
        # Create leaf accounts
        for acc_type, qb_accounts_list in grouped_accounts.items():
            for qb_account in qb_accounts_list:
                if not qb_account.clean_name:
                    continue
                
                normalized_name = self.normalize_account_name(qb_account.clean_name)
                code = self.generate_account_code(acc_type, existing_codes)
                
                # Determine parent and full name
                parent_name = root_accounts[acc_type][0]
                
                # Try to categorize expenses under subcategories
                if acc_type == 'EXPENSE':
                    name_lower = normalized_name.lower()
                    
                    if any(term in name_lower for term in ['auto', 'car', 'gas', 'fuel', 'insurance', 'repair']):
                        if 'insurance' in name_lower and 'auto' not in name_lower:
                            parent_name = "Expenses:House"  # Health/House insurance
                        else:
                            parent_name = "Expenses:Automobile"
                    elif any(term in name_lower for term in ['house', 'home', 'utility', 'electric', 'gas', 'water', 'sewer']):
                        if any(term in name_lower for term in ['electric', 'gas', 'water', 'sewer', 'phone', 'internet']):
                            parent_name = "Expenses:Utilities"
                        else:
                            parent_name = "Expenses:House"
                    elif any(term in name_lower for term in ['medical', 'doctor', 'dentist', 'prescription', 'health']):
                        parent_name = "Expenses:Medical"
                    elif any(term in name_lower for term in ['vacation', 'travel', 'hotel', 'tour']):
                        parent_name = "Expenses:Vacations"
                    elif any(term in name_lower for term in ['personal', 'entertainment', 'dining', 'hobby']):
                        parent_name = "Expenses:Personal"
                
                full_name = f"{parent_name}:{normalized_name}"
                
                gnu_accounts[full_name] = GnuCashAccount(
                    account_type=acc_type,
                    full_name=full_name,
                    short_name=normalized_name,
                    account_code=code,
                    description=normalized_name,
                    is_placeholder=False,
                    parent_path=parent_name
                )
        
        return gnu_accounts
    
    def convert_transactions(self, qb_transactions: List[QBTransaction], 
                           gnu_accounts: Dict[str, GnuCashAccount]) -> List[GnuCashTransaction]:
        """Convert QB transactions to GnuCash format with proper double-entry"""
        gnu_transactions = []
        
        # Create lookup from QB account names to actual GnuCash account names
        # This ensures consistency with the account hierarchy that was built
        qb_to_gnu_lookup = {}
        
        for full_name, gnu_account in gnu_accounts.items():
            # Map by account name (last part of full name)
            account_name = gnu_account.short_name.lower()
            qb_to_gnu_lookup[account_name] = full_name
            
            # Also map by keywords in the account name
            name_words = account_name.split()
            for word in name_words:
                if len(word) > 2:  # Skip short words
                    qb_to_gnu_lookup[word] = full_name
        
        def map_account(qb_account_name):
            """Map QB account name to actual created GnuCash account name"""
            if not qb_account_name:
                return 'Imbalance-USD'
            
            name_lower = qb_account_name.lower().strip()
            
            # Direct lookup in created accounts
            if name_lower in qb_to_gnu_lookup:
                return qb_to_gnu_lookup[name_lower]
            
            # Keyword matching with created accounts
            name_clean = re.sub(r'[^\w\s]', ' ', name_lower)
            words = name_clean.split()
            
            for word in words:
                if word in qb_to_gnu_lookup:
                    return qb_to_gnu_lookup[word]
            
            # Pattern-based matching for common cases
            if any(term in name_lower for term in ['bank', 'checking', 'savings']):
                # Find any bank account
                for full_name in gnu_accounts:
                    if 'bank' in full_name.lower():
                        return full_name
                return 'Assets:Current Assets'
                
            elif any(term in name_lower for term in ['credit', 'visa', 'card']):
                # Find any credit account
                for full_name in gnu_accounts:
                    if any(term in full_name.lower() for term in ['credit', 'visa', 'liability']):
                        return full_name
                return 'Liabilities:Credit Cards'
                
            elif any(term in name_lower for term in ['income', 'salary', 'distribution', 'tours', 'social']):
                # Find income accounts
                for full_name in gnu_accounts:
                    if 'income' in full_name.lower():
                        # Try to match specific income types
                        if 'distribution' in name_lower and 'distribution' in full_name.lower():
                            return full_name
                        elif 'tours' in name_lower and 'tours' in full_name.lower():
                            return full_name
                        elif 'social' in name_lower and 'social' in full_name.lower():
                            return full_name
                        elif 'interest' in name_lower and 'interest' in full_name.lower():
                            return full_name
                return 'Income:Other Income'
                
            else:
                # Default to miscellaneous expenses
                return 'Expenses:Miscellaneous'
        
        for qb_trans in qb_transactions:
            if not qb_trans.date or (qb_trans.debit == 0 and qb_trans.credit == 0):
                continue
            
            # Generate description
            description = qb_trans.get_description()
            
            # Map accounts using our proven logic
            account_name = map_account(qb_trans.account)
            split_account_name = map_account(qb_trans.split_account)
            
            # Create proper double-entry transactions
            # Each QB transaction creates exactly 2 GnuCash entries: one debit, one credit
            
            amount = qb_trans.debit if qb_trans.debit > 0 else qb_trans.credit
            if amount == 0:
                continue
            
            if qb_trans.debit > 0:
                # This account increased (got debited in QB terms)
                # Create debit entry for this account
                gnu_transactions.append(GnuCashTransaction(
                    date=qb_trans.date,
                    description=description,
                    account=account_name,
                    transfer_account=split_account_name,
                    amount=qb_trans.debit,
                    is_debit=True
                ))
                
                # Create corresponding credit entry for the other account
                gnu_transactions.append(GnuCashTransaction(
                    date=qb_trans.date,
                    description=description,
                    account=split_account_name,
                    transfer_account=account_name,
                    amount=qb_trans.debit,
                    is_debit=False
                ))
                
            elif qb_trans.credit > 0:
                # This account decreased (got credited in QB terms)
                # Create credit entry for this account
                gnu_transactions.append(GnuCashTransaction(
                    date=qb_trans.date,
                    description=description,
                    account=account_name,
                    transfer_account=split_account_name,
                    amount=qb_trans.credit,
                    is_debit=False
                ))
                
                # Create corresponding debit entry for the other account
                gnu_transactions.append(GnuCashTransaction(
                    date=qb_trans.date,
                    description=description,
                    account=split_account_name,
                    transfer_account=account_name,
                    amount=qb_trans.credit,
                    is_debit=True
                ))
        
        return gnu_transactions
    
    def find_best_account_match(self, qb_account_name: str, account_lookup: Dict[str, str]) -> str:
        """Find best matching GnuCash account"""
        if not qb_account_name:
            return "Imbalance-USD"
        
        # Clean the QB account name
        clean_name = re.sub(r'[^\w\s]', '', qb_account_name.lower().strip())
        
        # Direct match
        if clean_name in account_lookup:
            return account_lookup[clean_name]
        
        # Partial match
        for lookup_key, full_name in account_lookup.items():
            if lookup_key in clean_name or clean_name in lookup_key:
                return full_name
        
        # Keyword matching for common cases
        name_lower = clean_name
        
        if any(term in name_lower for term in ['bank', 'checking']):
            return "Assets:US Bank"  # Default to first bank
        elif 'credit' in name_lower or 'visa' in name_lower:
            return "Liabilities:AAA Visa Signature"
        elif 'income' in name_lower or 'salary' in name_lower:
            return "Income:Other Income"
        elif any(term in name_lower for term in ['expense', 'cost', 'fee']):
            return "Expenses:Miscellaneous"
        
        # Fallback
        return "Imbalance-USD"
    
    def write_accounts_csv(self, gnu_accounts: Dict[str, GnuCashAccount], filename: str):
        """Write accounts to GnuCash CSV format"""
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Write header
            header = ['Type', 'Full Account Name', 'Account Name', 'Account Code', 'Description',
                     'Account Color', 'Notes', 'Symbol', 'Namespace', 'Hidden', 'Tax Info', 'Placeholder']
            writer.writerow(header)
            
            # Sort accounts by code for proper order
            sorted_accounts = sorted(gnu_accounts.values(), key=lambda x: int(x.account_code))
            
            # Write accounts
            for account in sorted_accounts:
                writer.writerow(account.to_csv_row())
    
    def write_transactions_csv(self, gnu_transactions: List[GnuCashTransaction], filename: str, delimiter=';'):
        """Write transactions to GnuCash native CSV format"""
        import uuid
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile, delimiter=delimiter)
            
            # Write header in GnuCash format
            header = [
                'Date', 'Transaction ID', 'Number', 'Description', 'Notes', 
                'Commodity/Currency', 'Void Reason', 'Action', 'Memo',
                'Full Account Name', 'Account Name', 'Amount With Sym', 
                'Amount Num.', 'Value With Sym', 'Value Num.', 'Reconcile', 
                'Reconcile Date', 'Rate/Price'
            ]
            writer.writerow(header)
            
            # Group transactions by original QB transaction (same date, description, amount)
            transaction_groups = {}
            for trans in gnu_transactions:
                # Create a key to group related debit/credit pairs
                key = f"{trans.date}:{trans.description}:{trans.amount}"
                if key not in transaction_groups:
                    transaction_groups[key] = []
                transaction_groups[key].append(trans)
            
            # Sort by date
            def safe_date_sort(key):
                try:
                    date_str = key.split(':')[0]
                    return datetime.strptime(date_str, '%m/%d/%Y')
                except ValueError:
                    return datetime.min
            
            sorted_groups = sorted(transaction_groups.items(), key=lambda x: safe_date_sort(x[0]))
            
            # Write transactions in GnuCash format
            for group_key, trans_pair in sorted_groups:
                # Generate unique transaction ID for each QB transaction
                transaction_id = str(uuid.uuid4()).replace('-', '')
                
                for trans in trans_pair:
                    # Convert date to GnuCash format (YYYY-MM-DD would be better, but their export shows MM/DD/YYYY)
                    date_str = trans.date
                    
                    # Calculate amount using GnuCash account perspective
                    # Positive = money flowing INTO this account
                    # Negative = money flowing OUT OF this account
                    
                    # For assets and expenses: debit increases account (positive), credit decreases (negative)
                    # For liabilities and income: credit increases account (positive), debit decreases (negative)
                    
                    account_type = None
                    for full_name, gnu_account in gnu_accounts.items():
                        if full_name == trans.account:
                            account_type = gnu_account.account_type
                            break
                    
                    if account_type in ['ASSET', 'EXPENSE']:
                        # Assets/Expenses: debit = positive, credit = negative
                        if trans.is_debit:
                            amount_num = str(trans.amount)
                            amount_with_sym = f"${trans.amount}"
                        else:
                            amount_num = f"({trans.amount})"
                            amount_with_sym = f"$({trans.amount})"
                    else:
                        # Liabilities/Income: debit = negative, credit = positive  
                        if trans.is_debit:
                            amount_num = f"({trans.amount})"
                            amount_with_sym = f"$({trans.amount})"
                        else:
                            amount_num = str(trans.amount)
                            amount_with_sym = f"${trans.amount}"
                    
                    # Extract account name from full path
                    account_name = trans.account.split(':')[-1] if ':' in trans.account else trans.account
                    
                    row = [
                        date_str,                    # Date
                        transaction_id,              # Transaction ID
                        '',                          # Number
                        trans.description,           # Description  
                        '',                          # Notes
                        'CURRENCY::USD',             # Commodity/Currency
                        '',                          # Void Reason
                        '',                          # Action
                        '',                          # Memo
                        trans.account,               # Full Account Name
                        account_name,                # Account Name
                        amount_with_sym,             # Amount With Sym
                        amount_num,                  # Amount Num.
                        amount_with_sym,             # Value With Sym
                        amount_num,                  # Value Num.
                        'n',                         # Reconcile
                        '',                          # Reconcile Date
                        '1.0000'                     # Rate/Price
                    ]
                    writer.writerow(row)
    
    def generate_report(self, qb_accounts: Dict[str, QBAccount], 
                       qb_transactions: List[QBTransaction],
                       gnu_accounts: Dict[str, GnuCashAccount],
                       gnu_transactions: List[GnuCashTransaction]) -> str:
        """Generate conversion summary report"""
        
        report = []
        report.append("QuickBooks to GnuCash Conversion Report")
        report.append("=" * 50)
        report.append(f"Conversion Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")
        
        # Input summary
        report.append("INPUT SUMMARY:")
        report.append(f"  QuickBooks Accounts: {len(qb_accounts)}")
        report.append(f"  QuickBooks Transactions: {len(qb_transactions)}")
        report.append("")
        
        # Output summary
        report.append("OUTPUT SUMMARY:")
        report.append(f"  GnuCash Accounts: {len(gnu_accounts)}")
        report.append(f"  GnuCash Transactions: {len(gnu_transactions)}")
        report.append("")
        
        # Account breakdown
        type_counts = {}
        for account in gnu_accounts.values():
            type_counts[account.account_type] = type_counts.get(account.account_type, 0) + 1
        
        report.append("ACCOUNT BREAKDOWN:")
        for acc_type, count in sorted(type_counts.items()):
            report.append(f"  {acc_type}: {count}")
        report.append("")
        
        # Date range
        if gnu_transactions:
            dates = []
            for t in gnu_transactions:
                try:
                    if t.date and t.date.strip():
                        dates.append(datetime.strptime(t.date, '%m/%d/%Y'))
                except ValueError:
                    continue  # Skip invalid dates
            
            if dates:
                min_date = min(dates).strftime('%m/%d/%Y')
                max_date = max(dates).strftime('%m/%d/%Y')
                report.append(f"TRANSACTION DATE RANGE: {min_date} to {max_date}")
                report.append("")
        
        # Warnings
        if self.duplicate_transactions:
            report.append(f"NOTES:")
            report.append(f"  Removed {len(self.duplicate_transactions)} duplicate transactions")
            report.append("")
        
        return "\n".join(report)

if __name__ == "__main__":
    from qb_parser import QuickBooksParser
    
    # Test the generator
    parser = QuickBooksParser()
    generator = GnuCashGenerator()
    
    test_file = "/media/chris/USB321FD/accounts export.CSV"
    
    print("Testing GnuCash Generator...")
    
    # Parse QB data
    qb_accounts, qb_transactions = parser.parse_file(test_file)
    print(f"✓ Parsed {len(qb_accounts)} QB accounts, {len(qb_transactions)} transactions")
    
    # Generate GnuCash data
    gnu_accounts = generator.build_account_hierarchy(qb_accounts)
    gnu_transactions = generator.convert_transactions(qb_transactions, gnu_accounts)
    
    print(f"✓ Generated {len(gnu_accounts)} GnuCash accounts, {len(gnu_transactions)} transactions")
    
    # Write output files
    generator.write_accounts_csv(gnu_accounts, "/media/chris/USB321FD/gnucash_accounts_enhanced.csv")
    generator.write_transactions_csv(gnu_transactions, "/media/chris/USB321FD/gnucash_transactions_enhanced.csv")
    
    # Generate report
    report = generator.generate_report(qb_accounts, qb_transactions, gnu_accounts, gnu_transactions)
    with open("/media/chris/USB321FD/conversion_report.txt", 'w') as f:
        f.write(report)
    
    print("✓ Files written:")
    print("  - gnucash_accounts_enhanced.csv")
    print("  - gnucash_transactions_enhanced.csv") 
    print("  - conversion_report.txt")
    print("\n" + report)