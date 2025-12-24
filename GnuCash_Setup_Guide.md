# QuickBooks to GnuCash Migration Guide

## Overview
This guide will help you migrate your QuickBooks data to GnuCash with all accounts and transaction history from the beginning of 2025.

## Files Included
- `gnucash_accounts_import.csv` - Your complete chart of accounts (69 accounts)
- `gnucash_import.csv` - All transactions (656 transactions)
- `gnucash_account_list.txt` - Human-readable account list for reference

## Step-by-Step Setup

### Step 1: Install GnuCash
1. Download GnuCash from https://www.gnucash.org/download/
2. Install following the standard Windows installer process

### Step 2: Create New GnuCash File
1. Open GnuCash
2. Choose "Create a new set of accounts"
3. Select "New Book Options" → Skip the account setup wizard (we'll import instead)
4. Save your new file (e.g., "Personal_Finances_2025.gnucash")

### Step 3: Import Chart of Accounts
1. **File → Import → Import Accounts from CSV**
2. Select `gnucash_accounts_import.csv`
3. Click "Next" through the import wizard
4. Verify the account structure looks correct
5. Click "Apply" to import all 69 accounts

**Expected Result:** You should see your account tree with:
- Assets (US Bank, PNC Bank, House)
- Liabilities (AAA Visa Signature)
- Income (Interest, Social Security, SEP Distribution)
- Expenses (Auto, House, Medical, Utilities, Vacations, etc.)

### Step 4: Import Transactions
1. **File → Import → Import Transactions from CSV**
2. Select `gnucash_import.csv`
3. **Important:** In the import dialog, map columns as follows:
   - Date → Date
   - Description → Description
   - Account → Account
   - Transfer → Transfer Account
   - Debit → Deposit
   - Credit → Withdrawal

4. Click "Next"
5. Review account mappings - GnuCash should automatically match most accounts
6. For any unmapped accounts, select the appropriate account from the dropdown
7. Click "Apply" to import all 656 transactions

### Step 5: Verify Import
1. Check your account balances match what you expect from QuickBooks
2. Review a few transactions to ensure they imported correctly
3. Check that split transactions (like paychecks) imported properly

## Account Structure Overview

Your accounts are organized as follows:

### Assets (1000-1999)
- **1010** US Bank (your main bank account)
- **1020** PNC Bank (secondary bank account)  
- **1500** House (779 Cindy Blair Way)

### Liabilities (2000-2999)
- **2010** AAA Visa Signature/Comenity Cap

### Income (4000-4999)
- **4010** Interest Income
- **4020** Social Security
- **4030** Distribution From SEP

### Expenses (6000-7999)
- **6100-6199** Auto expenses (insurance, gas, maintenance, etc.)
- **6200-6299** Clothing
- **6300-6399** Computer expenses
- **6400-6499** Contributions & donations
- **6500-6599** Health insurance
- **6600-6699** House expenses (groceries, insurance, landscaping, etc.)
- **6700-6799** Interest expense
- **6800-6899** Medical expenses
- **6900-6999** Miscellaneous & personal
- **7000-7099** Personal services
- **7100-7199** Professional fees
- **7200-7299** Utilities
- **7300-7399** Vacations
- **7900** Reconciliation discrepancies

## Tips for Success

### Account Matching
- During transaction import, if accounts don't auto-match, use the dropdown to select the correct account
- Look for similar names (e.g., "Electricity" should match "Expenses:Utilities:Electricity")

### Split Transactions
- GnuCash handles split transactions well - your paychecks with tax deductions should import correctly
- Review paycheck transactions to ensure all splits imported properly

### Reconciliation
- After import, reconcile your bank accounts with your most recent statements
- Use GnuCash's built-in reconciliation tool: **Actions → Reconcile**

### Ongoing Use
- Set up scheduled transactions for recurring items (mortgage, utilities, etc.)
- Use GnuCash's budgeting features to track spending categories
- Regular backups: **File → Export → Export Accounts** and save to a safe location

## Troubleshooting

### If Account Import Fails
- Ensure you selected the correct CSV file
- Check that the file isn't already open in another program
- Try closing and reopening GnuCash

### If Transaction Import Fails
- Verify account structure was imported first
- Check column mappings in the import dialog
- Import in smaller batches if needed (split the CSV file)

### If Balances Don't Match
- Check for duplicate transactions
- Verify all QuickBooks accounts were included in the export
- Look for any transactions with zero amounts that might have been skipped

## Support Resources
- GnuCash Manual: https://www.gnucash.org/docs.phtml
- Community Support: https://lists.gnucash.org/mailman/listinfo/gnucash-user
- Wiki: https://wiki.gnucash.org/

## Migration Complete!
Once imported, you'll have:
- ✓ Complete chart of accounts matching your QuickBooks structure
- ✓ All transaction history from 2025
- ✓ Proper account relationships and categories
- ✓ Ready to continue entering new transactions manually

Your financial data is now in GnuCash and ready for ongoing personal finance management without subscription fees!