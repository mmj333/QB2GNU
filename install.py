#!/usr/bin/env python3
"""
Installation script for QuickBooks to GnuCash Converter
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def install_dependencies():
    """Install required Python packages"""
    print("Installing Python dependencies...")
    
    packages = [
        'chardet>=4.0.0',  # Better encoding detection
    ]
    
    for package in packages:
        try:
            print(f"Installing {package}...")
            subprocess.check_call([
                sys.executable, "-m", "pip", "install", package
            ], stdout=subprocess.DEVNULL)
            print(f"✅ {package}")
        except subprocess.CalledProcessError:
            print(f"⚠️ Failed to install {package} (optional)")

def create_desktop_shortcut():
    """Create desktop shortcut (Windows)"""
    if sys.platform != "win32":
        return
    
    try:
        import winshell
        from win32com.client import Dispatch
        
        desktop = winshell.desktop()
        path = os.path.join(desktop, "QB2GnuCash.lnk")
        target = os.path.join(os.getcwd(), "qb2gnucash.py")
        
        shell = Dispatch('WScript.Shell')
        shortcut = shell.CreateShortCut(path)
        shortcut.Targetpath = sys.executable
        shortcut.Arguments = f'"{target}"'
        shortcut.WorkingDirectory = os.getcwd()
        shortcut.IconLocation = sys.executable
        shortcut.save()
        
        print(f"✅ Desktop shortcut created: {path}")
    except ImportError:
        print("⚠️ Cannot create desktop shortcut (winshell not available)")

def setup_file_associations():
    """Setup file associations for .csv files (Windows)"""
    if sys.platform != "win32":
        return
    
    print("Setting up file associations...")
    # This would require registry modifications
    # For now, just inform the user
    print("ℹ️ To associate CSV files with the converter:")
    print("   Right-click a CSV file → Open with → Choose another app")
    print("   Browse to qb2gnucash.py and select it")

def verify_installation():
    """Verify the installation works"""
    print("\\nVerifying installation...")
    
    try:
        # Test imports
        from qb_parser import QuickBooksParser
        from gnucash_generator import GnuCashGenerator
        print("✅ Core modules loaded")
        
        # Test GUI imports
        try:
            import tkinter as tk
            print("✅ GUI available")
        except ImportError:
            print("⚠️ GUI not available (tkinter missing)")
        
        # Test parser
        parser = QuickBooksParser()
        print("✅ Parser initialized")
        
        # Test generator
        generator = GnuCashGenerator()
        print("✅ Generator initialized")
        
        print("\\n🎉 Installation verification successful!")
        return True
        
    except Exception as e:
        print(f"❌ Installation verification failed: {e}")
        return False

def main():
    """Main installation process"""
    print("QuickBooks to GnuCash Converter - Installation")
    print("=" * 50)
    
    # Check Python version
    if sys.version_info < (3, 7):
        print("❌ Python 3.7 or higher required")
        print(f"   Current version: {sys.version}")
        return False
    
    print(f"✅ Python {sys.version.split()[0]}")
    
    # Install dependencies
    install_dependencies()
    
    # Create shortcuts (Windows only)
    if sys.platform == "win32":
        create_desktop_shortcut()
        setup_file_associations()
    
    # Verify installation
    if verify_installation():
        print("\\n" + "=" * 50)
        print("INSTALLATION COMPLETE!")
        print("\\nUsage:")
        print("  GUI mode:     python qb2gnucash.py")
        print("  Command line: python qb2gnucash.py file.csv")
        print("  Help:         python qb2gnucash.py --help")
        print("\\nFor Windows users:")
        print("  Double-click qb2gnucash.py to launch GUI")
        return True
    else:
        print("\\n❌ Installation failed")
        return False

if __name__ == "__main__":
    success = main()
    
    if not success:
        input("\\nPress Enter to exit...")
        sys.exit(1)