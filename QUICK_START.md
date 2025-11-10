# 🚀 Quick Start Guide - Running the AI Concept Synthesizer

## Step-by-Step Instructions

### 1. **Prerequisites Check**

First, make sure you have:
- ✅ Python 3.8 or higher installed
- ✅ Ollama installed and running
- ✅ Required Python packages installed

### 2. **Install Dependencies** (if not already done)

Open a terminal/command prompt in the project directory and run:

```bash
pip install -r requirements.txt
```

Or if you're using Python 3 specifically:

```bash
python -m pip install -r requirements.txt
```

### 3. **Start Ollama** (if not already running)

Open a **separate terminal/command prompt** and run:

```bash
ollama serve
```

Keep this terminal open - Ollama needs to be running in the background.

**Note:** If you don't have the required model, pull it first:
```bash
ollama pull llama3.2:1b
```

(Check `config.py` to see which model is configured - default is `llama3.2:1b`)

### 4. **Verify Setup** (Optional but Recommended)

Run the setup verification script:

```bash
python check_setup.py
```

This will check:
- ✅ All dependencies are installed
- ✅ Ollama is running and accessible
- ✅ Embedding model can be loaded
- ✅ Vector database can be initialized

### 5. **Start the Website**

In your main terminal (in the project directory), run:

```bash
streamlit run app.py
```

Or if `streamlit` command is not found:

```bash
python -m streamlit run app.py
```

### 6. **Access the Website**

The terminal will show:
```
You can now view your Streamlit app in your browser.

Local URL: http://localhost:8501
Network URL: http://192.168.x.x:8501
```

**Open your web browser** and go to: **http://localhost:8501**

---

## 🎯 Using the Website

### First Time Setup:

1. **Add Knowledge to Database** (Optional but Recommended):
   - Use the sidebar to upload PDF/text files
   - Or load from Wikipedia/arXiv
   - This improves the quality of generated concepts

2. **Enter a Query**:
   - Type your problem or question in the main text area
   - Example: "How can zero-trust architecture be enhanced using generative AI?"
   - Click "Generate Concepts"

3. **View Results**:
   - **Concepts Tab**: See generated hybrid concepts with scores
   - **Analysis Tab**: View identified domains and analogies
   - **Debug Tab**: Technical details (for developers)

---

## ⚠️ Troubleshooting

### Problem: "ModuleNotFoundError"
**Solution:** Install missing packages:
```bash
pip install -r requirements.txt
```

### Problem: "Cannot connect to Ollama"
**Solution:** 
1. Make sure Ollama is running: `ollama serve`
2. Check if the model is installed: `ollama list`
3. Pull the model if needed: `ollama pull llama3.2:1b`

### Problem: "Port 8501 already in use"
**Solution:** 
- Close other Streamlit apps
- Or use a different port: `streamlit run app.py --server.port 8502`

### Problem: Website loads but shows errors
**Solution:**
1. Check the terminal for error messages
2. Run `python check_setup.py` to verify setup
3. Make sure Ollama is running in a separate terminal

### Problem: "No concepts generated"
**Solution:**
- Add some documents to the database first (use sidebar)
- Try a more specific query
- Check the Debug tab for error details

---

## 📝 Quick Commands Reference

```bash
# Install dependencies
pip install -r requirements.txt

# Check setup
python check_setup.py

# Start Ollama (in separate terminal)
ollama serve

# Start website
streamlit run app.py

# Start on different port
streamlit run app.py --server.port 8502
```

---

## 🎉 You're Ready!

Once the website opens in your browser, you can:
- ✅ Enter queries and generate concepts
- ✅ Upload documents to build knowledge base
- ✅ Explore generated hybrid solutions
- ✅ View domain analysis and analogies

**Happy concept synthesizing!** 🚀

