#!/usr/bin/env python3
"""
Build script for creating Windows executable
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def build_executable():
    """Build Windows executable using PyInstaller"""
    
    print("Building QuickBooks to GnuCash Converter for Windows...")
    
    # Check if PyInstaller is available
    try:
        import PyInstaller
    except ImportError:
        print("PyInstaller not found. Installing...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
    
    # Build directory
    build_dir = Path("dist")
    
    # Clean previous build
    if build_dir.exists():
        shutil.rmtree(build_dir)
    
    # PyInstaller command
    cmd = [
        "pyinstaller",
        "--onefile",                    # Single executable
        "--windowed",                   # No console window
        "--name", "QB2GnuCash",        # Executable name
        "--icon", "icon.ico",          # Icon (if available)
        "--add-data", "qb_parser.py;.", # Include parser module
        "--add-data", "gnucash_generator.py;.", # Include generator module
        "qb2gnu_gui_simple.py"        # Main GUI file
    ]
    
    # Check if icon exists
    if not Path("icon.ico").exists():
        print("Icon file not found, building without icon...")
        cmd = [c for c in cmd if c != "--icon" and c != "icon.ico"]
    
    print(f"Running: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("Build successful!")
        
        # Show output files
        exe_path = build_dir / "QB2GnuCash.exe"
        if exe_path.exists():
            print(f"Executable created: {exe_path}")
            print(f"Size: {exe_path.stat().st_size / 1024 / 1024:.1f} MB")
        
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"Build failed: {e}")
        print(f"Output: {e.stdout}")
        print(f"Error: {e.stderr}")
        return False

def create_installer_script():
    """Create NSIS installer script for Windows"""
    
    nsis_script = '''
; QuickBooks to GnuCash Converter Installer
; Created with NSIS

!define APPNAME "QB2GnuCash"
!define APPVERSION "1.0"
!define APPEXE "QB2GnuCash.exe"

Name "${APPNAME}"
OutFile "${APPNAME}_Installer.exe"
InstallDir "$PROGRAMFILES\\${APPNAME}"
RequestExecutionLevel admin

Page directory
Page instfiles

Section "Install"
    SetOutPath "$INSTDIR"
    File "dist\\${APPEXE}"
    
    ; Create start menu shortcut
    CreateDirectory "$SMPROGRAMS\\${APPNAME}"
    CreateShortCut "$SMPROGRAMS\\${APPNAME}\\${APPNAME}.lnk" "$INSTDIR\\${APPEXE}"
    CreateShortCut "$SMPROGRAMS\\${APPNAME}\\Uninstall.lnk" "$INSTDIR\\uninstall.exe"
    
    ; Create desktop shortcut
    CreateShortCut "$DESKTOP\\${APPNAME}.lnk" "$INSTDIR\\${APPEXE}"
    
    ; Write uninstaller
    WriteUninstaller "$INSTDIR\\uninstall.exe"
    
    ; Add to Add/Remove Programs
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APPNAME}" \\
                     "DisplayName" "${APPNAME}"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APPNAME}" \\
                     "UninstallString" "$INSTDIR\\uninstall.exe"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APPNAME}" \\
                     "DisplayVersion" "${APPVERSION}"
SectionEnd

Section "Uninstall"
    Delete "$INSTDIR\\${APPEXE}"
    Delete "$INSTDIR\\uninstall.exe"
    RMDir "$INSTDIR"
    
    Delete "$SMPROGRAMS\\${APPNAME}\\${APPNAME}.lnk"
    Delete "$SMPROGRAMS\\${APPNAME}\\Uninstall.lnk"
    RMDir "$SMPROGRAMS\\${APPNAME}"
    Delete "$DESKTOP\\${APPNAME}.lnk"
    
    DeleteRegKey HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${APPNAME}"
SectionEnd
'''
    
    with open("installer.nsi", "w") as f:
        f.write(nsis_script)
    
    print("Created installer.nsi script")
    print("To create installer, run: makensis installer.nsi")

def create_batch_files():
    """Create convenient batch files for Windows users"""
    
    # Batch file to run the converter
    run_batch = '''@echo off
echo QuickBooks to GnuCash Converter
echo ================================
echo.
echo Starting converter...
python qb2gnu_gui_simple.py
pause
'''
    
    with open("run_converter.bat", "w") as f:
        f.write(run_batch)
    
    # Batch file to install dependencies
    install_batch = '''@echo off
echo Installing Python dependencies...
echo.
pip install chardet
echo.
echo Dependencies installed!
echo You can now run the converter.
pause
'''
    
    with open("install_deps.bat", "w") as f:
        f.write(install_batch)
    
    print("Created batch files:")
    print("  - run_converter.bat")
    print("  - install_deps.bat")

def main():
    """Main build process"""
    print("QuickBooks to GnuCash Converter - Build Script")
    print("=" * 50)
    
    # Change to script directory
    os.chdir(Path(__file__).parent)
    
    # Build executable
    if build_executable():
        print("\\n✓ Windows executable built successfully!")
    else:
        print("\\n✗ Build failed!")
        return False
    
    # Create installer script
    create_installer_script()
    print("\\n✓ Installer script created")
    
    # Create batch files
    create_batch_files()
    print("\\n✓ Batch files created")
    
    print("\\n" + "=" * 50)
    print("BUILD COMPLETE!")
    print("\\nFiles created:")
    print("  - dist/QB2GnuCash.exe (Windows executable)")
    print("  - installer.nsi (NSIS installer script)")
    print("  - run_converter.bat (Run with Python)")
    print("  - install_deps.bat (Install dependencies)")
    
    return True

if __name__ == "__main__":
    main()