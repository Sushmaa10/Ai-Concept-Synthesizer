import sys
import requests
from pathlib import Path

def check_ollama():
    try:
        import config
        response = requests.get(f"{config.OLLAMA_BASE_URL}/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get('models', [])
            model_names = [m.get('name', '') for m in models]
            if config.LLM_MODEL in model_names:
                print("✓ Ollama is running and model is available")
                return True
            else:
                print(f"Ollama is running but model '{config.LLM_MODEL}' not found")
                print(f"Available models: {', '.join(model_names)}")
                print(f"Run: ollama pull {config.LLM_MODEL}")
                return False
        else:
            print(f"Ollama returned status code {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("Cannot connect to Ollama")
        print("Make sure Ollama is running: ollama serve")
        return False
    except Exception as e:
        print(f"Error checking Ollama: {e}")
        return False

def check_embeddings():
    try:
        from utils.embeddings import get_embedding_model
        print("Loading embedding model (this may take a moment on first run)...")
        model = get_embedding_model()
        test_embedding = model.embed("test")
        if test_embedding is not None and len(test_embedding) > 0:
            print("✓ Embedding model loaded successfully")
            return True
        else:
            print("Embedding model failed to generate embeddings")
            return False
    except Exception as e:
        print(f"Error loading embedding model: {e}")
        return False

def check_vector_db():
    try:
        from utils.vector_db import get_vector_db
        db = get_vector_db()
        domains = db.get_all_domains()
        print(f"✓ Vector database initialized (contains {len(domains)} domains)")
        if domains:
            print(f"Domains: {', '.join(domains[:5])}")
            if len(domains) > 5:
                print(f"... and {len(domains) - 5} more")
        else:
            print("No data in database yet. Use the UI or data_ingestion.py to add documents.")
        return True
    except Exception as e:
        print(f"Error initializing vector database: {e}")
        return False

def check_dependencies():
    required_packages = [
        'streamlit',
        'langchain',
        'langchain_community',
        'langgraph',
        'chromadb',
        'sentence_transformers',
        'pypdf'
    ]
    missing = []
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing.append(package)
    if missing:
        print(f"Missing packages: {', '.join(missing)}")
        print("Run: pip install -r requirements.txt")
        return False
    else:
        print("✓ All required packages are installed")
        return True

def check_directories():
    import config
    dirs_to_check = [
        config.DATA_DIR,
        config.DOCUMENTS_DIR,
        config.VECTOR_DB_DIR
    ]
    all_exist = True
    for dir_path in dirs_to_check:
        if not dir_path.exists():
            print(f"Directory missing: {dir_path}")
            all_exist = False
    if all_exist:
        print("✓ All required directories exist")
    return all_exist

def main():
    print("=" * 50)
    print("AI Concept Synthesizer - Setup Verification")
    print("=" * 50)
    print()
    checks = [
        ("Dependencies", check_dependencies),
        ("Directories", check_directories),
        ("Ollama", check_ollama),
        ("Embeddings", check_embeddings),
        ("Vector Database", check_vector_db)
    ]
    results = []
    for name, check_func in checks:
        print(f"\n[{name}]")
        result = check_func()
        results.append(result)
    print("\n" + "=" * 50)
    if all(results):
        print("All checks passed! You're ready to use the system.")
        print("\nStart the application with: streamlit run app.py")
    else:
        print("Some checks failed. Please fix the issues above.")
        sys.exit(1)

if __name__ == "__main__":
    main()
