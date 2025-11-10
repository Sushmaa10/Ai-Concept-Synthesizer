# Windows Setup Guide

## ⚠️ Important: Use `python -m pip` instead of `pip` on Windows

On Windows PowerShell, the `pip` command may not be recognized. Always use:
```powershell
python -m pip install -r requirements.txt
```

## Installing Dependencies

### Method 1: Using Python module (Recommended)
```powershell
python -m pip install -r requirements.txt
```

### Method 2: Activate Virtual Environment First
If you have a virtual environment (`.venv` folder exists):

```powershell
# Activate the virtual environment
.\.venv\Scripts\Activate.ps1

# Then install dependencies
pip install -r requirements.txt
```

**Note:** If you get an execution policy error when activating, run:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Method 3: Using py launcher
```powershell
py -m pip install -r requirements.txt
```

## ⚠️ Disk Space Error

If you see **"No space left on device"** error:

1. **Free up disk space** on your C: drive (at least 5-10 GB recommended)
2. **Check disk space:**
   ```powershell
   Get-PSDrive C | Select-Object Used,Free
   ```
3. **Clean temporary files:**
   ```powershell
   # Clean Python cache
   python -m pip cache purge
   
   # Clean Windows temp files (run as Administrator)
   cleanmgr /d C:
   ```
4. **Install to a different location** (if you have space on another drive):
   ```powershell
   # Create a custom packages directory on another drive
   python -m pip install -r requirements.txt --target "D:\PythonPackages"
   
   # Then add to PYTHONPATH
   $env:PYTHONPATH = "D:\PythonPackages;$env:PYTHONPATH"
   ```

## Troubleshooting

### Virtual Environment Issues
To create a fresh virtual environment:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Quick Start Commands

After installing dependencies:
```powershell
# Verify setup
python check_setup.py

# Start the application
streamlit run app.py
```

