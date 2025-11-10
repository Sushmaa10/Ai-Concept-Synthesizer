# 🐍 Running in Virtual Environment (venv)

## Step-by-Step Guide

### 1. **Create Virtual Environment**

Open a terminal/command prompt in your project directory (`C:\Users\sushm\OneDrive\Desktop\ACS`) and run:

**Windows:**
```bash
python -m venv venv
```

**Mac/Linux:**
```bash
python3 -m venv venv
```

This creates a `venv` folder in your project directory.

### 2. **Activate Virtual Environment**

**Windows (PowerShell):**
```powershell
.\venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
venv\Scripts\activate.bat
```

**Mac/Linux:**
```bash
source venv/bin/activate
```

✅ **You'll know it's activated when you see `(venv)` at the start of your command prompt:
```
(venv) C:\Users\sushm\OneDrive\Desktop\ACS>
```

### 3. **Install Dependencies**

With the virtual environment activated, install all required packages:

```bash
pip install -r requirements.txt
```

### 4. **Verify Installation** (Optional)

```bash
python check_setup.py
```

### 5. **Start Ollama** (in a separate terminal)

Open a **new terminal** (keep venv terminal open) and run:
```bash
ollama serve
```

### 6. **Run the Website**

In your **venv terminal** (where you activated venv), run:

```bash
streamlit run app.py
```

---

## 🔄 Daily Usage

### Every time you want to run the website:

1. **Open terminal in project directory**
2. **Activate venv:**
   - Windows: `venv\Scripts\activate.bat`
   - Mac/Linux: `source venv/bin/activate`
3. **Run:** `streamlit run app.py`

### To deactivate venv (when done):

```bash
deactivate
```

---

## 📝 Quick Reference

```bash
# Create venv (one time only)
python -m venv venv

# Activate venv (Windows)
venv\Scripts\activate.bat

# Activate venv (Mac/Linux)
source venv/bin/activate

# Install dependencies (one time, after creating venv)
pip install -r requirements.txt

# Run website
streamlit run app.py

# Deactivate venv
deactivate
```

---

## ⚠️ Troubleshooting

### Problem: "Activate.ps1 cannot be loaded"
**Solution (Windows PowerShell):**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```
Then try activating again.

### Problem: "python: command not found"
**Solution:** Use `python3` instead of `python` on Mac/Linux

### Problem: "venv not recognized"
**Solution:** Make sure you're in the project directory where `app.py` is located

---

## ✅ Benefits of Using venv

- ✅ Isolated dependencies (won't conflict with other projects)
- ✅ Clean environment
- ✅ Easy to recreate if needed
- ✅ Best practice for Python projects

