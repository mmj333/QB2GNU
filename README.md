# QuickBooks to GnuCash Converter

> **ALPHA/BETA SOFTWARE - USE WITH CAUTION**
>
> This tool is in early development. While it works for many use cases, it may produce unexpected results. **Always verify converted data before relying on it for financial decisions.** Use at your own risk, preferably with supervision from someone familiar with both QuickBooks and GnuCash. No warranty expressed or implied.

A tool to convert QuickBooks CSV exports to GnuCash import format with automatic account structure creation and transaction mapping.

## Features

✅ **Automatic Account Creation** - Generates properly structured GnuCash account hierarchy  
✅ **Smart Transaction Mapping** - Intelligently maps QB transactions to GnuCash format  
✅ **Robust CSV Parsing** - Handles various QB export formats and encoding issues  
✅ **User-Friendly GUI** - Simple drag-and-drop interface for Windows users  
✅ **Validation & Reporting** - Validates input and provides detailed conversion reports  
✅ **Batch Processing** - Creates ZIP files with all necessary import files  

## Quick Start

### For Windows Users (Recommended)

1. **Download** the `QB2GnuCash.exe` file
2. **Double-click** to run the converter
3. **Browse** to select your QuickBooks CSV export
4. **Choose** output directory (default: Desktop)
5. **Click** "Convert to GnuCash"
6. **Import** the generated files into GnuCash

### For Python Users

1. **Clone** or download this repository
2. **Install** Python 3.7+ if not already installed
3. **Run** `python qb2gnu_gui_simple.py`
4. **Follow** the same steps as above

## Exporting from QuickBooks

### QuickBooks Desktop

1. **Reports** → **Accountant & Taxes** → **General Ledger**
2. **Customize Report** → Set date range (usually full year)
3. **Export** → **CSV file**
4. **Save** the file with a descriptive name

### QuickBooks Online

1. **Reports** → **All Reports** → **Accountant Reports**
2. **General Ledger** → Set date range
3. **Export** → **Export to CSV**
4. **Download** the exported file

## Importing to GnuCash

The converter creates two CSV files:

### 1. Import Accounts First
- **File** → **Import** → **Import Accounts from CSV**
- Select `*_accounts_*.csv`
- **Review** account structure and click **Apply**

### 2. Import Transactions Second  
- **File** → **Import** → **Import Transactions from CSV**
- Select `*_transactions_*.csv`
- **Map columns**: Date→Date, Description→Description, etc.
- **Review** account mappings and click **Apply**

## File Structure

```
QB2GnuCash/
├── qb2gnu_gui_simple.py      # Main GUI application
├── qb_parser.py              # QuickBooks CSV parser
├── gnucash_generator.py      # GnuCash file generator
├── build_windows.py          # Windows build script
├── requirements.txt          # Python dependencies
├── README.md                 # This file
└── dist/
    └── QB2GnuCash.exe        # Windows executable
```

## Advanced Features

### Command Line Usage

For advanced users, the converter can be used programmatically:

```python
from qb_parser import QuickBooksParser
from gnucash_generator import GnuCashGenerator

# Parse QuickBooks data
parser = QuickBooksParser()
qb_accounts, qb_transactions = parser.parse_file("export.csv")

# Generate GnuCash files
generator = GnuCashGenerator()
gnu_accounts = generator.build_account_hierarchy(qb_accounts)
gnu_transactions = generator.convert_transactions(qb_transactions, gnu_accounts)

# Write output files
generator.write_accounts_csv(gnu_accounts, "accounts.csv")
generator.write_transactions_csv(gnu_transactions, "transactions.csv")
```

### Customization

The converter includes intelligent account categorization that can be customized by modifying the patterns in `gnucash_generator.py`:

- **Asset Detection**: Bank, checking, savings, cash accounts
- **Liability Detection**: Credit cards, loans, payables
- **Income Detection**: Salary, interest, business income
- **Expense Detection**: Auto, medical, utilities, etc.

## Troubleshooting

### Common Issues

**"File validation failed"**
- Ensure you exported the full General Ledger from QuickBooks
- Check that the CSV includes all required columns (Type, Date, Account, etc.)

**"Encoding error"** 
- The converter automatically detects file encoding
- If issues persist, try opening the CSV in Excel and re-saving

**"Missing accounts in GnuCash"**
- Import accounts CSV first, then transactions CSV
- Check that account names match between the two files

**"Duplicate transactions"**
- The converter automatically removes duplicates
- Check the conversion report for details

### Support Files

The converter creates several helpful files:

- `*_report_*.txt` - Detailed conversion summary
- `*_accounts_*.csv` - GnuCash account structure
- `*_transactions_*.csv` - GnuCash transactions
- `*_gnucash_import_*.zip` - All files bundled together

## Technical Requirements

### Windows Executable
- **Windows 7** or later
- **No additional software** required

### Python Version
- **Python 3.7+**
- **Tkinter** (included with Python)
- **Optional**: chardet for better encoding detection

## Building from Source

### Windows Executable

```bash
python build_windows.py
```

This creates:
- `dist/QB2GnuCash.exe` - Standalone executable
- `installer.nsi` - NSIS installer script
- Batch files for Python users

### Requirements

```bash
pip install -r requirements.txt
```

## License

This project is released under the MIT License. See LICENSE file for details.

## Version History

### v1.0 (2025-10-12)
- ✅ Initial release
- ✅ Full QB CSV parsing with encoding detection
- ✅ Intelligent account hierarchy generation
- ✅ Transaction conversion with smart mapping
- ✅ Windows GUI with progress tracking
- ✅ Batch ZIP output with detailed reporting
- ✅ Windows executable packaging

## Contributing

Contributions welcome! Please feel free to submit pull requests or open issues for:

- Additional QuickBooks export formats
- Enhanced account categorization rules
- UI/UX improvements
- Bug fixes and optimizations

## Support

For support, please:

1. **Check** this README and troubleshooting section
2. **Review** the conversion report for specific errors
3. **Open an issue** on GitHub with:
   - Your QuickBooks version
   - Sample CSV data (with sensitive info removed)
   - Error messages or unexpected behavior

---

**Made with ❤️ for small business owners escaping QuickBooks subscription fees!**