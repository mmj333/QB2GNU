#!/usr/bin/env python3
"""
QuickBooks to GnuCash Converter - Simple GUI Application
Windows-friendly interface without external dependencies
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import tkinter.scrolledtext as scrolledtext
import os
import sys
import threading
from datetime import datetime
import zipfile
from pathlib import Path

from qb_parser import QuickBooksParser
from gnucash_generator import GnuCashGenerator

class QB2GnuCashGUI:
    """Main GUI application for QB to GnuCash conversion"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("QuickBooks to GnuCash Converter v1.0")
        self.root.geometry("700x500")
        self.root.minsize(600, 400)
        
        # Configure style
        style = ttk.Style()
        style.theme_use('clam')
        
        # Variables
        self.input_file = tk.StringVar()
        self.output_dir = tk.StringVar(value=os.path.expanduser("~/Desktop"))
        self.progress_var = tk.DoubleVar()
        self.status_var = tk.StringVar(value="Ready to convert QuickBooks data")
        
        # Initialize processors
        self.parser = QuickBooksParser()
        self.generator = GnuCashGenerator()
        
        self.setup_ui()
        
        # Center window
        self.center_window()
    
    def setup_ui(self):
        """Setup the user interface"""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="QuickBooks to GnuCash Converter", 
                               font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Input file section
        ttk.Label(main_frame, text="QuickBooks CSV File:", font=('Arial', 10, 'bold')).grid(
            row=1, column=0, sticky=tk.W, pady=(0, 5))
        
        input_frame = ttk.Frame(main_frame)
        input_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        input_frame.columnconfigure(0, weight=1)
        
        self.input_entry = ttk.Entry(input_frame, textvariable=self.input_file, 
                                    font=('Arial', 9), state='readonly')
        self.input_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        
        browse_btn = ttk.Button(input_frame, text="Browse...", command=self.browse_input_file)
        browse_btn.grid(row=0, column=1)
        
        # Info area
        info_frame = ttk.LabelFrame(main_frame, text="Instructions", padding="10")
        info_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 15))
        
        info_text = """1. Export your QuickBooks data to CSV format
2. Select the CSV file using Browse button above
3. Choose output directory below
4. Click Convert to GnuCash
5. Import the generated files into GnuCash"""
        
        ttk.Label(info_frame, text=info_text, font=('Arial', 9), justify=tk.LEFT).pack(anchor=tk.W)
        
        # Output directory section
        ttk.Label(main_frame, text="Output Directory:", font=('Arial', 10, 'bold')).grid(
            row=4, column=0, sticky=tk.W, pady=(0, 5))
        
        output_frame = ttk.Frame(main_frame)
        output_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        output_frame.columnconfigure(0, weight=1)
        
        output_entry = ttk.Entry(output_frame, textvariable=self.output_dir, 
                                font=('Arial', 9), state='readonly')
        output_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        
        output_browse_btn = ttk.Button(output_frame, text="Browse...", 
                                      command=self.browse_output_dir)
        output_browse_btn.grid(row=0, column=1)
        
        # Options frame
        options_frame = ttk.LabelFrame(main_frame, text="Conversion Options", padding="5")
        options_frame.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 15))
        
        self.create_zip = tk.BooleanVar(value=True)
        self.include_report = tk.BooleanVar(value=True)
        self.validate_input = tk.BooleanVar(value=True)
        self.csv_delimiter = tk.StringVar(value=';')  # Default to semicolon
        
        ttk.Checkbutton(options_frame, text="Create ZIP file with all outputs", 
                       variable=self.create_zip).grid(row=0, column=0, sticky=tk.W)
        ttk.Checkbutton(options_frame, text="Include conversion report", 
                       variable=self.include_report).grid(row=1, column=0, sticky=tk.W)
        ttk.Checkbutton(options_frame, text="Validate input file", 
                       variable=self.validate_input).grid(row=2, column=0, sticky=tk.W)
        
        # CSV delimiter choice
        delimiter_frame = ttk.Frame(options_frame)
        delimiter_frame.grid(row=3, column=0, sticky=tk.W, pady=(5, 0))
        
        ttk.Label(delimiter_frame, text="CSV format:").pack(side=tk.LEFT)
        ttk.Radiobutton(delimiter_frame, text="Semicolon (;)", variable=self.csv_delimiter, 
                       value=';').pack(side=tk.LEFT, padx=(10, 5))
        ttk.Radiobutton(delimiter_frame, text="Comma (,)", variable=self.csv_delimiter, 
                       value=',').pack(side=tk.LEFT)
        
        # Convert button
        self.convert_btn = ttk.Button(main_frame, text="Convert to GnuCash", 
                                     command=self.start_conversion)
        self.convert_btn.grid(row=7, column=0, columnspan=3, pady=15)
        
        # Progress bar
        self.progress_bar = ttk.Progressbar(main_frame, variable=self.progress_var, 
                                           length=400, mode='determinate')
        self.progress_bar.grid(row=8, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 5))
        
        # Status label
        self.status_label = ttk.Label(main_frame, textvariable=self.status_var, 
                                     font=('Arial', 9), foreground='blue')
        self.status_label.grid(row=9, column=0, columnspan=3, pady=(0, 10))
        
        # Log text area
        log_frame = ttk.LabelFrame(main_frame, text="Conversion Log", padding="5")
        log_frame.grid(row=10, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        main_frame.rowconfigure(10, weight=1)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=8, font=('Consolas', 9))
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Bottom buttons
        bottom_frame = ttk.Frame(main_frame)
        bottom_frame.grid(row=11, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))
        
        ttk.Button(bottom_frame, text="Clear Log", command=self.clear_log).pack(side=tk.LEFT)
        ttk.Button(bottom_frame, text="Open Output Folder", 
                  command=self.open_output_folder).pack(side=tk.LEFT, padx=(10, 0))
        ttk.Button(bottom_frame, text="About", command=self.show_about).pack(side=tk.LEFT, padx=(10, 0))
        ttk.Button(bottom_frame, text="Exit", command=self.root.quit).pack(side=tk.RIGHT)
        
        # Initial log message
        self.log("QuickBooks to GnuCash Converter v1.0 Ready")
        self.log("Select your QuickBooks CSV export file to begin conversion")
        self.log("")
    
    def center_window(self):
        """Center the window on screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def browse_input_file(self):
        """Browse for input CSV file"""
        file_path = filedialog.askopenfilename(
            title="Select QuickBooks CSV Export",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        
        if file_path:
            self.input_file.set(file_path)
            self.log(f"Selected file: {os.path.basename(file_path)}")
            
            if self.validate_input.get():
                self.validate_file(file_path)
    
    def browse_output_dir(self):
        """Browse for output directory"""
        dir_path = filedialog.askdirectory(title="Select Output Directory")
        if dir_path:
            self.output_dir.set(dir_path)
            self.log(f"Output directory: {dir_path}")
    
    def validate_file(self, file_path):
        """Validate the selected QB file"""
        self.log("Validating QuickBooks CSV file...")
        
        try:
            is_valid, issues = self.parser.validate_file(file_path)
            
            if is_valid:
                self.log("✓ File validation passed")
                self.status_var.set("File validated successfully")
            else:
                self.log("⚠ File validation issues:")
                for issue in issues:
                    self.log(f"  - {issue}")
                self.status_var.set("File validation failed")
                
        except Exception as e:
            self.log(f"✗ Validation error: {str(e)}")
            self.status_var.set("Validation error")
    
    def log(self, message):
        """Add message to log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\\n")
        self.log_text.see(tk.END)
        self.root.update()
    
    def clear_log(self):
        """Clear the log text"""
        self.log_text.delete(1.0, tk.END)
    
    def open_output_folder(self):
        """Open the output folder in file explorer"""
        output_path = self.output_dir.get()
        if os.path.exists(output_path):
            if sys.platform == "win32":
                os.startfile(output_path)
            elif sys.platform == "darwin":
                os.system(f"open '{output_path}'")
            else:
                os.system(f"xdg-open '{output_path}'")
    
    def show_about(self):
        """Show about dialog"""
        about_text = """QuickBooks to GnuCash Converter v1.0

A simple tool to convert QuickBooks CSV exports 
to GnuCash import format.

Features:
• Automatic account structure creation
• Transaction conversion with proper mapping
• Validation and error reporting
• Batch processing with ZIP output

Created with Python and Tkinter
Compatible with Windows, Mac, and Linux"""
        
        messagebox.showinfo("About", about_text)
    
    def start_conversion(self):
        """Start the conversion process in a separate thread"""
        if not self.input_file.get():
            messagebox.showerror("Error", "Please select a QuickBooks CSV file first.")
            return
        
        if not os.path.exists(self.input_file.get()):
            messagebox.showerror("Error", "Selected file does not exist.")
            return
        
        if not os.path.exists(self.output_dir.get()):
            messagebox.showerror("Error", "Output directory does not exist.")
            return
        
        # Disable convert button and start progress
        self.convert_btn.configure(state='disabled')
        self.progress_var.set(0)
        self.status_var.set("Starting conversion...")
        
        # Start conversion in separate thread
        thread = threading.Thread(target=self.convert_file, daemon=True)
        thread.start()
    
    def convert_file(self):
        """Convert the QB file to GnuCash format"""
        try:
            input_path = self.input_file.get()
            output_path = self.output_dir.get()
            
            self.log("="*50)
            self.log("Starting QuickBooks to GnuCash conversion")
            self.log(f"Input file: {os.path.basename(input_path)}")
            self.log(f"Output directory: {output_path}")
            self.log("")
            
            # Step 1: Parse QB file
            self.status_var.set("Parsing QuickBooks data...")
            self.progress_var.set(10)
            self.log("Parsing QuickBooks CSV file...")
            
            qb_accounts, qb_transactions = self.parser.parse_file(input_path)
            
            self.log(f"✓ Found {len(qb_accounts)} accounts")
            self.log(f"✓ Found {len(qb_transactions)} transactions")
            
            # Check for parsing errors
            errors = self.parser.get_errors()
            if errors:
                self.log(f"⚠ {len(errors)} parsing warnings:")
                for error in errors[:5]:  # Show first 5
                    self.log(f"  - {error}")
                if len(errors) > 5:
                    self.log(f"  ... and {len(errors) - 5} more")
            
            self.progress_var.set(30)
            
            # Step 2: Generate GnuCash accounts
            self.status_var.set("Generating GnuCash accounts...")
            self.log("\\nGenerating GnuCash account structure...")
            
            gnu_accounts = self.generator.build_account_hierarchy(qb_accounts)
            self.log(f"✓ Created {len(gnu_accounts)} GnuCash accounts")
            
            self.progress_var.set(50)
            
            # Step 3: Convert transactions
            self.status_var.set("Converting transactions...")
            self.log("Converting transactions...")
            
            gnu_transactions = self.generator.convert_transactions(qb_transactions, gnu_accounts)
            self.log(f"✓ Converted {len(gnu_transactions)} transactions")
            
            self.progress_var.set(70)
            
            # Step 4: Write output files
            self.status_var.set("Writing output files...")
            self.log("\\nWriting output files...")
            
            base_name = Path(input_path).stem
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            # Output file paths
            accounts_file = os.path.join(output_path, f"{base_name}_accounts_{timestamp}.csv")
            transactions_file = os.path.join(output_path, f"{base_name}_transactions_{timestamp}.csv")
            
            # Use selected delimiter
            delimiter = self.csv_delimiter.get()
            
            self.generator.write_accounts_csv(gnu_accounts, accounts_file)
            self.generator.write_transactions_csv(gnu_transactions, transactions_file, delimiter)
            
            self.log(f"✓ Accounts file: {os.path.basename(accounts_file)}")
            self.log(f"✓ Transactions file: {os.path.basename(transactions_file)}")
            
            output_files = [accounts_file, transactions_file]
            
            self.progress_var.set(85)
            
            # Step 5: Generate report (optional)
            if self.include_report.get():
                self.log("Generating conversion report...")
                
                report = self.generator.generate_report(qb_accounts, qb_transactions, 
                                                      gnu_accounts, gnu_transactions)
                
                report_file = os.path.join(output_path, f"{base_name}_report_{timestamp}.txt")
                with open(report_file, 'w', encoding='utf-8') as f:
                    f.write(report)
                
                self.log(f"✓ Report file: {os.path.basename(report_file)}")
                output_files.append(report_file)
            
            self.progress_var.set(95)
            
            # Step 6: Create ZIP file (optional)
            if self.create_zip.get():
                self.log("Creating ZIP archive...")
                
                zip_file = os.path.join(output_path, f"{base_name}_gnucash_import_{timestamp}.zip")
                
                with zipfile.ZipFile(zip_file, 'w', zipfile.ZIP_DEFLATED) as zf:
                    for file_path in output_files:
                        zf.write(file_path, os.path.basename(file_path))
                
                self.log(f"✓ ZIP file: {os.path.basename(zip_file)}")
            
            self.progress_var.set(100)
            self.status_var.set("Conversion completed successfully!")
            
            self.log("")
            self.log("="*50)
            self.log("CONVERSION COMPLETED SUCCESSFULLY!")
            self.log("")
            self.log("Next steps:")
            self.log("1. Open GnuCash")
            self.log("2. File → Import → Import Accounts from CSV")
            self.log("3. Select the accounts CSV file")
            self.log("4. File → Import → Import Transactions from CSV") 
            self.log("5. Select the transactions CSV file")
            self.log("")
            
            # Show success message
            messagebox.showinfo("Success", 
                              f"Conversion completed successfully!\\n\\n"
                              f"Files created:\\n"
                              f"• {os.path.basename(accounts_file)}\\n"
                              f"• {os.path.basename(transactions_file)}\\n"
                              f"{'• ' + os.path.basename(report_file) if self.include_report.get() else ''}")
            
        except Exception as e:
            self.log(f"\\n✗ Conversion failed: {str(e)}")
            self.status_var.set("Conversion failed")
            messagebox.showerror("Error", f"Conversion failed:\\n\\n{str(e)}")
        
        finally:
            # Re-enable convert button
            self.convert_btn.configure(state='normal')
    
    def run(self):
        """Start the GUI application"""
        self.root.mainloop()

def main():
    """Main entry point"""
    try:
        app = QB2GnuCashGUI()
        app.run()
    except Exception as e:
        messagebox.showerror("Error", f"Failed to start application:\\n\\n{str(e)}")

if __name__ == "__main__":
    main()