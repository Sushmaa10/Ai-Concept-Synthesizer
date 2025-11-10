# Installing Ollama on Windows

## Step 1: Download and Install Ollama

1. **Visit the Ollama website:**
   - Go to: https://ollama.ai/download
   - Or directly: https://ollama.ai/download/windows

2. **Download the Windows installer:**
   - Click "Download for Windows"
   - This will download `OllamaSetup.exe`

3. **Run the installer:**
   - Double-click `OllamaSetup.exe`
   - Follow the installation wizard
   - Ollama will be installed to: `C:\Users\<YourUsername>\AppData\Local\Programs\Ollama\`

4. **Verify installation:**
   - Close and reopen your PowerShell terminal
   - Run: `ollama --version`
   - You should see the version number

## Step 2: Pull the Required Model

After Ollama is installed, pull the Llama 3.1 8B model:

```powershell
ollama pull llama3.1:8b-instruct
```

**Note:** This will download approximately 4.7 GB, so ensure you have:
- Sufficient disk space
- Stable internet connection
- Time (download may take 10-30 minutes depending on speed)

## Step 3: Verify the Model

Check if the model is available:

```powershell
ollama list
```

You should see `llama3.1:8b-instruct` in the list.

## Step 4: Start Ollama Service

Ollama runs as a service, but you can also start it manually:

```powershell
ollama serve
```

**Note:** Keep this terminal window open while using the AI Concept Synthesizer.

## Alternative: Install via Winget (if available)

If you have Windows Package Manager (winget) installed:

```powershell
winget install Ollama.Ollama
```

## Troubleshooting

### Ollama command not found after installation

1. **Close and reopen PowerShell** - The PATH is updated during installation
2. **Restart your computer** if the above doesn't work
3. **Manually add to PATH:**
   - Add: `C:\Users\<YourUsername>\AppData\Local\Programs\Ollama\` to your system PATH
   - Or use the full path: `C:\Users\<YourUsername>\AppData\Local\Programs\Ollama\ollama.exe pull llama3.1:8b-instruct`

### Check if Ollama is running

```powershell
# Check if Ollama service is running
Get-Service -Name "Ollama" -ErrorAction SilentlyContinue

# Or test the API
curl http://localhost:11434/api/tags
```

### Port already in use

If port 11434 is already in use, you can:
1. Stop the conflicting service
2. Or change the port in `config.py` to use a different port

## Quick Start Commands

After installation:

```powershell
# 1. Pull the model
ollama pull llama3.1:8b-instruct

# 2. Start Ollama (in a separate terminal, keep it running)
ollama serve

# 3. In your project terminal, verify setup
.\.venv\Scripts\Activate.ps1
python check_setup.py

# 4. Start the application
streamlit run app.py
```

