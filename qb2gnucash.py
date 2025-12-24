#!/usr/bin/env python3
"""
QuickBooks to GnuCash Converter - Main Application
Complete command-line and GUI converter tool
"""

import sys
import os
import argparse
from pathlib import Path

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from qb_parser import QuickBooksParser
from gnucash_generator import GnuCashGenerator

def command_line_convert(input_file, output_dir=None, create_zip=True, include_report=True):
    """Command line conversion function"""
    
    if not output_dir:
        output_dir = Path.cwd()
    else:
        output_dir = Path(output_dir)
    
    output_dir.mkdir(exist_ok=True)
    
    print("QuickBooks to GnuCash Converter")
    print("=" * 40)
    print(f"Input: {input_file}")
    print(f"Output: {output_dir}")
    print()
    
    # Initialize
    parser = QuickBooksParser()
    generator = GnuCashGenerator()
    
    # Validate input
    print("Validating input file...")
    is_valid, issues = parser.validate_file(input_file)
    
    if not is_valid:
        print("❌ Validation failed:")
        for issue in issues:
            print(f"  - {issue}")
        return False
    
    print("✅ Validation passed")
    
    # Parse
    print("\\nParsing QuickBooks data...")
    qb_accounts, qb_transactions = parser.parse_file(input_file)
    print(f"✅ Found {len(qb_accounts)} accounts, {len(qb_transactions)} transactions")
    
    # Convert
    print("\\nGenerating GnuCash data...")
    gnu_accounts = generator.build_account_hierarchy(qb_accounts)
    gnu_transactions = generator.convert_transactions(qb_transactions, gnu_accounts)
    print(f"✅ Created {len(gnu_accounts)} accounts, {len(gnu_transactions)} transactions")
    
    # Write files
    print("\\nWriting output files...")
    base_name = Path(input_file).stem
    
    accounts_file = output_dir / f"{base_name}_accounts.csv"
    transactions_file = output_dir / f"{base_name}_transactions.csv"
    
    generator.write_accounts_csv(gnu_accounts, str(accounts_file))
    generator.write_transactions_csv(gnu_transactions, str(transactions_file))
    
    print(f"✅ {accounts_file.name}")
    print(f"✅ {transactions_file.name}")
    
    output_files = [accounts_file, transactions_file]
    
    # Report
    if include_report:
        report_file = output_dir / f"{base_name}_report.txt"
        report = generator.generate_report(qb_accounts, qb_transactions, gnu_accounts, gnu_transactions)
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"✅ {report_file.name}")
        output_files.append(report_file)
    
    # ZIP
    if create_zip:
        import zipfile
        zip_file = output_dir / f"{base_name}_gnucash_import.zip"
        
        with zipfile.ZipFile(zip_file, 'w', zipfile.ZIP_DEFLATED) as zf:
            for file_path in output_files:
                zf.write(file_path, file_path.name)
        
        print(f"✅ {zip_file.name}")
    
    print("\\n🎉 Conversion completed successfully!")
    print("\\nNext steps:")
    print("1. Open GnuCash")
    print("2. Import accounts CSV first")
    print("3. Import transactions CSV second")
    
    return True

def launch_gui():
    """Launch the GUI application"""
    try:
        from qb2gnu_gui_simple import main as gui_main
        gui_main()
    except ImportError as e:
        print(f"GUI not available: {e}")
        print("Run with --help for command line options")

def main():
    """Main entry point"""
    
    parser = argparse.ArgumentParser(
        description="Convert QuickBooks CSV exports to GnuCash import format",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  qb2gnucash.py                           # Launch GUI
  qb2gnucash.py export.csv               # Convert with defaults
  qb2gnucash.py export.csv -o ~/Desktop  # Specify output directory
  qb2gnucash.py export.csv --no-zip      # Don't create ZIP file
        """
    )
    
    parser.add_argument('input_file', nargs='?', 
                       help='QuickBooks CSV export file')
    parser.add_argument('-o', '--output', 
                       help='Output directory (default: current directory)')
    parser.add_argument('--no-zip', action='store_true',
                       help="Don't create ZIP file")
    parser.add_argument('--no-report', action='store_true',
                       help="Don't create conversion report")
    parser.add_argument('--gui', action='store_true',
                       help='Force GUI mode')
    
    args = parser.parse_args()
    
    # If no input file or GUI requested, launch GUI
    if not args.input_file or args.gui:
        launch_gui()
        return
    
    # Validate input file
    if not Path(args.input_file).exists():
        print(f"Error: File '{args.input_file}' not found")
        return 1
    
    # Run command line conversion
    success = command_line_convert(
        args.input_file,
        args.output,
        create_zip=not args.no_zip,
        include_report=not args.no_report
    )
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())