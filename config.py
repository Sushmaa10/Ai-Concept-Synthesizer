"""
Configuration file for AI Concept Synthesizer
"""
import os
from pathlib import Path


BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
DOCUMENTS_DIR = DATA_DIR / "documents"
VECTOR_DB_DIR = DATA_DIR / "vector_db"


DATA_DIR.mkdir(exist_ok=True)
DOCUMENTS_DIR.mkdir(exist_ok=True)
VECTOR_DB_DIR.mkdir(exist_ok=True)


OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

LLM_MODEL = "llama3.2:3b" 

EMBEDDING_MODEL = "BAAI/bge-m3"
EMBEDDING_DIMENSION = 1024  


VECTOR_DB_NAME = "concept_synthesizer_db"
COLLECTION_NAME = "domain_knowledge"


DOMAIN_SIMILARITY_THRESHOLD = 0.3 
ANALOGY_SIMILARITY_THRESHOLD = 0.4  
MAX_DOMAINS_TO_RETRIEVE = 2  
MAX_CHUNKS_PER_DOMAIN = 3  

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

MIN_DOMAIN_CITATIONS = 2
NOVELTY_SCORE_RANGE = (0, 10)
FEASIBILITY_SCORE_RANGE = (0, 10)

