#!/usr/bin/env python3
"""
Enhanced QuickBooks CSV Parser
Handles various QB export formats with robust error handling
"""

import csv
import re
from datetime import datetime
try:
    import chardet
except ImportError:
    chardet = None
from decimal import Decimal, InvalidOperation
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass

@dataclass
class QBTransaction:
    """Represents a QuickBooks transaction"""
    trans_type: str
    date: str
    check_num: str
    name: str
    memo: str
    account: str
    split_account: str
    debit: Decimal
    credit: Decimal
    balance: Decimal
    
    def get_amount(self) -> Decimal:
        """Get the transaction amount (positive for debit, negative for credit)"""
        return self.debit if self.debit > 0 else -self.credit
    
    def get_description(self) -> str:
        """Generate a clean description for the transaction"""
        parts = []
        
        # Add check number if present
        if self.check_num and self.check_num.strip():
            parts.append(f"#{self.check_num}")
        
        # Add name if present and different from memo
        if self.name and self.name.strip() and self.name != self.memo:
            parts.append(self.name)
        
        # Add memo if present
        if self.memo and self.memo.strip():
            parts.append(self.memo)
        
        return " - ".join(parts) if parts else f"{self.trans_type} Transaction"

@dataclass
class QBAccount:
    """Represents a QuickBooks account"""
    original_name: str
    clean_name: str
    account_type: str
    account_code: str = ""
    is_asset: bool = False
    is_liability: bool = False
    is_income: bool = False
    is_expense: bool = False

class QuickBooksParser:
    """Enhanced parser for QuickBooks CSV exports"""
    
    def __init__(self):
        self.accounts = {}
        self.transactions = []
        self.encoding = None
        self.errors = []
        
        # Common QB account patterns
        self.asset_patterns = [
            r'^\d+.*(?:bank|cash|checking|savings|asset)',
            r'house|property|equipment|furniture'
        ]
        
        self.liability_patterns = [
            r'credit.*card|visa|mastercard|loan|mortgage',
            r'payable|liability'
        ]
        
        self.income_patterns = [
            r'income|salary|wage|interest.*income|social.*security',
            r'distribution|dividend|rental.*income'
        ]
        
        self.expense_patterns = [
            r'expense|auto|medical|utility|insurance|tax',
            r'grocery|gas|electric|phone|internet'
        ]
    
    def detect_encoding(self, file_path: str) -> str:
        """Detect file encoding using multiple methods"""
        if chardet:
            try:
                # Try to detect with chardet
                with open(file_path, 'rb') as f:
                    raw_data = f.read(10000)  # Read first 10KB
                    result = chardet.detect(raw_data)
                    
                    # Override chardet for known problematic encodings with QB files
                    detected_encoding = result.get('encoding', '').lower()
                    if detected_encoding in ['cp949', 'shift_jis', 'euc-kr']:
                        # These are often misdetected for QB files with special chars
                        pass
                    elif result['confidence'] > 0.8:
                        return result['encoding']
            except Exception:
                pass
        
        # Try common encodings in order of likelihood for QB exports
        encodings = ['cp1252', 'latin-1', 'iso-8859-1', 'utf-8', 'utf-16']
        
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    f.read(1000)  # Try to read first 1KB
                return encoding
            except UnicodeDecodeError:
                continue
        
        # Fallback to latin-1 (handles any byte sequence)
        return 'latin-1'
    
    def clean_amount(self, amount_str: str) -> Decimal:
        """Clean and convert amount string to decimal"""
        if not amount_str or amount_str.strip() == '':
            return Decimal('0')
        
        # Remove any non-numeric characters except decimal point and minus
        cleaned = re.sub(r'[^\d.-]', '', str(amount_str).strip())
        
        try:
            return Decimal(cleaned) if cleaned else Decimal('0')
        except InvalidOperation:
            self.errors.append(f"Invalid amount format: {amount_str}")
            return Decimal('0')
    
    def clean_account_name(self, account: str) -> str:
        """Clean account name for consistency"""
        if not account:
            return ""
        
        # Remove account numbers and bullet characters
        cleaned = re.sub(r'^\d+\s*[•·�]\s*', '', account.strip())
        
        # Replace problematic characters
        cleaned = cleaned.replace('/', '-').replace('\\', '-')
        
        # Remove extra whitespace
        cleaned = re.sub(r'\s+', ' ', cleaned).strip()
        
        return cleaned
    
    def parse_date(self, date_str: str) -> str:
        """Parse QuickBooks date format with validation"""
        if not date_str or date_str.strip() == '':
            return ""
        
        date_str = date_str.strip()
        
        # Skip obvious non-dates
        if date_str.lower() in ['type', 'date', 'deposit', 'check', 'general journal']:
            return ""
        
        # Common QB date formats
        date_formats = ['%m/%d/%Y', '%m/%d/%y', '%Y-%m-%d', '%d/%m/%Y']
        
        for fmt in date_formats:
            try:
                date_obj = datetime.strptime(date_str, fmt)
                return date_obj.strftime('%m/%d/%Y')  # Standardize to MM/DD/YYYY
            except ValueError:
                continue
        
        # Only log error for actual date-like strings
        if any(char.isdigit() for char in date_str):
            self.errors.append(f"Invalid date format: {date_str}")
        return date_str  # Return as-is if parsing fails
    
    def categorize_account(self, account_name: str) -> Tuple[str, bool, bool, bool, bool]:
        """Categorize account by type"""
        name_lower = account_name.lower()
        
        # Check asset patterns
        for pattern in self.asset_patterns:
            if re.search(pattern, name_lower, re.IGNORECASE):
                return "ASSET", True, False, False, False
        
        # Check liability patterns
        for pattern in self.liability_patterns:
            if re.search(pattern, name_lower, re.IGNORECASE):
                return "LIABILITY", False, True, False, False
        
        # Check income patterns
        for pattern in self.income_patterns:
            if re.search(pattern, name_lower, re.IGNORECASE):
                return "INCOME", False, False, True, False
        
        # Check expense patterns
        for pattern in self.expense_patterns:
            if re.search(pattern, name_lower, re.IGNORECASE):
                return "EXPENSE", False, False, False, True
        
        # Default to expense if uncertain
        return "EXPENSE", False, False, False, True
    
    def extract_accounts_from_csv(self, file_path: str) -> Dict[str, QBAccount]:
        """Extract unique accounts from QB CSV"""
        accounts = {}
        
        self.encoding = self.detect_encoding(file_path)
        
        try:
            with open(file_path, 'r', encoding=self.encoding) as csvfile:
                reader = csv.reader(csvfile)
                
                for row_num, row in enumerate(reader, 1):
                    if len(row) < 12:
                        continue
                    
                    # Skip header row
                    if row[0] == "Type":
                        continue
                    
                    # Extract account names from various columns
                    potential_accounts = [
                        row[6] if len(row) > 6 else "",  # Account column
                        row[8] if len(row) > 8 else "",  # Split account column
                    ]
                    
                    # Also check for account header rows
                    if row[0] and not row[1] and ('•' in row[0] or '·' in row[0] or '�' in row[0]):
                        potential_accounts.append(row[0])
                    
                    for account_raw in potential_accounts:
                        if not account_raw or account_raw.strip() == "":
                            continue
                        
                        # Skip obvious non-accounts (descriptions, amounts, etc.)
                        if any(skip in account_raw.lower() for skip in [
                            'deposit', 'check', 'transfer', 'payment', 'withdrawal',
                            'void:', 'total ', 'balance'
                        ]):
                            continue
                        
                        # Clean the account name
                        clean_name = self.clean_account_name(account_raw)
                        if not clean_name or len(clean_name) < 2:
                            continue
                        
                        # Skip if it looks like a description rather than account
                        if any(desc in clean_name.lower() for desc in [
                            'for ', 'from ', 'on ', 'in ', 'at ', 'to ',
                            'check #', '#', 'ap ', 'void', 'refund'
                        ]):
                            continue
                        
                        # Categorize the account
                        acc_type, is_asset, is_liability, is_income, is_expense = self.categorize_account(clean_name)
                        
                        # Store the account
                        if clean_name not in accounts:
                            accounts[clean_name] = QBAccount(
                                original_name=account_raw,
                                clean_name=clean_name,
                                account_type=acc_type,
                                is_asset=is_asset,
                                is_liability=is_liability,
                                is_income=is_income,
                                is_expense=is_expense
                            )
        
        except Exception as e:
            self.errors.append(f"Error reading file: {str(e)}")
            return {}
        
        return accounts
    
    def parse_transactions(self, file_path: str) -> List[QBTransaction]:
        """Parse transactions from QB CSV"""
        transactions = []
        current_account = ""
        
        self.encoding = self.detect_encoding(file_path)
        
        try:
            with open(file_path, 'r', encoding=self.encoding) as csvfile:
                reader = csv.reader(csvfile)
                
                for row_num, row in enumerate(reader, 1):
                    if len(row) < 12:
                        continue
                    
                    # Skip header row
                    if row[0] == "Type":
                        continue
                    
                    # Check for account header rows
                    if row[0] and not row[1] and ('•' in row[0] or '·' in row[0] or '�' in row[0]):
                        current_account = self.clean_account_name(row[0])
                        continue
                    
                    # Skip total rows and empty rows
                    if (not row[1] or 
                        row[0].startswith('Total ') or 
                        (row[0] == '' and row[1] == '')):
                        continue
                    
                    try:
                        # Extract transaction data with correct QB CSV column mapping
                        # QB CSV format: ["", "Type", "Date", "Num", "Adj", "Name", "Memo", "Account", "Clr", "Split", "Debit", "Credit", "Balance"]
                        trans_type = row[1].strip() if len(row) > 1 and row[1] else ""
                        date = self.parse_date(row[2]) if len(row) > 2 else ""
                        check_num = row[3].strip() if len(row) > 3 and row[3] else ""
                        name = row[5].strip() if len(row) > 5 and row[5] else ""
                        memo = row[6].strip() if len(row) > 6 and row[6] else ""
                        account = self.clean_account_name(row[7]) if len(row) > 7 and row[7] else current_account
                        split_account = self.clean_account_name(row[9]) if len(row) > 9 and row[9] else ""
                        debit = self.clean_amount(row[10]) if len(row) > 10 else Decimal('0')
                        credit = self.clean_amount(row[11]) if len(row) > 11 else Decimal('0')
                        balance = self.clean_amount(row[12]) if len(row) > 12 else Decimal('0')
                        
                        # Skip zero-amount transactions
                        if debit == 0 and credit == 0:
                            continue
                        
                        # Create transaction
                        transaction = QBTransaction(
                            trans_type=trans_type,
                            date=date,
                            check_num=check_num,
                            name=name,
                            memo=memo,
                            account=account,
                            split_account=split_account,
                            debit=debit,
                            credit=credit,
                            balance=balance
                        )
                        
                        transactions.append(transaction)
                        
                    except Exception as e:
                        self.errors.append(f"Error parsing row {row_num}: {str(e)}")
                        continue
        
        except Exception as e:
            self.errors.append(f"Error reading file: {str(e)}")
            return []
        
        return transactions
    
    def parse_file(self, file_path: str) -> Tuple[Dict[str, QBAccount], List[QBTransaction]]:
        """Parse both accounts and transactions from QB CSV"""
        self.errors = []  # Reset errors
        
        accounts = self.extract_accounts_from_csv(file_path)
        transactions = self.parse_transactions(file_path)
        
        return accounts, transactions
    
    def get_errors(self) -> List[str]:
        """Get list of parsing errors"""
        return self.errors
    
    def validate_file(self, file_path: str) -> Tuple[bool, List[str]]:
        """Validate if file appears to be a QB CSV export"""
        issues = []
        
        try:
            encoding = self.detect_encoding(file_path)
            with open(file_path, 'r', encoding=encoding) as csvfile:
                # Read first few lines
                lines = []
                for i, line in enumerate(csvfile):
                    lines.append(line)
                    if i >= 10:  # Read first 10 lines
                        break
                
                # Check for QB CSV header
                if not lines:
                    issues.append("File appears to be empty")
                    return False, issues
                
                first_line = lines[0].strip()
                if not ('"Type"' in first_line or 'Type' in first_line):
                    issues.append("File doesn't appear to be a QuickBooks CSV export (missing 'Type' header)")
                
                # Check for required columns
                required_cols = ['Type', 'Date', 'Account', 'Debit', 'Credit']
                header_lower = first_line.lower()
                
                for col in required_cols:
                    if col.lower() not in header_lower:
                        issues.append(f"Missing required column: {col}")
                
                # Check for transaction data
                has_transactions = False
                for line in lines[1:]:
                    if line.strip() and not line.startswith('Total '):
                        reader = csv.reader([line])
                        try:
                            row = next(reader)
                            if len(row) >= 12 and row[1]:  # Has date
                                has_transactions = True
                                break
                        except:
                            continue
                
                if not has_transactions:
                    issues.append("No transaction data found in file")
        
        except Exception as e:
            issues.append(f"Error reading file: {str(e)}")
        
        return len(issues) == 0, issues

if __name__ == "__main__":
    # Test the parser
    parser = QuickBooksParser()
    
    # Try to find test file
    import os
    test_files = [
        "/media/chris/USB321FD/accounts export.CSV",
        "accounts_export.CSV",
        "test_qb_export.csv"
    ]
    
    test_file = None
    for f in test_files:
        if os.path.exists(f):
            test_file = f
            break
    
    if not test_file:
        print("No test file found. Parser is ready for use.")
        print("Usage: parser.parse_file('path_to_qb_export.csv')")
        exit(0)
    
    # Validate file
    is_valid, validation_issues = parser.validate_file(test_file)
    print(f"File validation: {'PASSED' if is_valid else 'FAILED'}")
    if validation_issues:
        for issue in validation_issues:
            print(f"  - {issue}")
    
    if is_valid:
        # Parse file
        accounts, transactions = parser.parse_file(test_file)
        
        print(f"\n✓ Parsed {len(accounts)} accounts")
        print(f"✓ Parsed {len(transactions)} transactions")
        
        # Show account breakdown
        asset_count = sum(1 for acc in accounts.values() if acc.is_asset)
        liability_count = sum(1 for acc in accounts.values() if acc.is_liability)
        income_count = sum(1 for acc in accounts.values() if acc.is_income)
        expense_count = sum(1 for acc in accounts.values() if acc.is_expense)
        
        print(f"\nAccount breakdown:")
        print(f"  Assets: {asset_count}")
        print(f"  Liabilities: {liability_count}")
        print(f"  Income: {income_count}")
        print(f"  Expenses: {expense_count}")
        
        # Show errors if any
        errors = parser.get_errors()
        if errors:
            print(f"\nWarnings/Errors ({len(errors)}):")
            for error in errors[:10]:  # Show first 10
                print(f"  - {error}")
            if len(errors) > 10:
                print(f"  ... and {len(errors) - 10} more")