"""
Data ingestion script for populating the vector database
"""
import argparse
from pathlib import Path
from utils.vector_db import get_vector_db
from utils.document_loader import DocumentLoader
import config

def ingest_documents(directory: str, domain: str = "general"):
    """
    Ingest all documents from a directory
    
    Args:
        directory: Path to directory containing documents
        domain: Domain name for the documents
    """
    dir_path = Path(directory)
    if not dir_path.exists():
        print(f"Directory not found: {directory}")
        return
    
    loader = DocumentLoader()
    vector_db = get_vector_db()
    
    pdf_files = list(dir_path.glob("*.pdf"))
    txt_files = list(dir_path.glob("*.txt"))
    all_files = pdf_files + txt_files
    
    if not all_files:
        print(f"No PDF or text files found in {directory}")
        return
    
    print(f"Found {len(all_files)} files. Processing...")
    
    all_chunks = []
    all_metadatas = []
    all_ids = []
    
    for file_path in all_files:
        print(f"Processing: {file_path.name}")
        
        try:
            if file_path.suffix == '.pdf':
                text = loader.load_pdf(str(file_path))
            else:
                text = loader.load_text_file(str(file_path))
            
            chunks_data = loader.chunk_with_headings(text)
            
            for j, chunk_data in enumerate(chunks_data):
                chunk_id = f"{file_path.stem}_{j}"
                all_ids.append(chunk_id)
                all_chunks.append(chunk_data['text'])
                all_metadatas.append({
                    'source': file_path.name,
                    'domain': domain,
                    'heading': chunk_data.get('heading', 'Content')
                })
        
        except Exception as e:
            print(f"Error processing {file_path.name}: {e}")
    
    if all_chunks:
        try:
            vector_db.add_documents(all_chunks, all_metadatas, all_ids)
            print(f"Successfully added {len(all_chunks)} chunks to database!")
        except Exception as e:
            print(f"Error adding to database: {e}")

def ingest_wikipedia(topic: str, domain: str = None):
    """Ingest content from Wikipedia"""
    if domain is None:
        domain = topic.lower()
    
    loader = DocumentLoader()
    vector_db = get_vector_db()
    
    print(f"Loading Wikipedia article: {topic}")
    
    try:
        text = loader.load_from_wikipedia(topic)
        
        chunks_data = loader.chunk_with_headings(text)
        
        chunks = [c['text'] for c in chunks_data]
        metadatas = [{
            'source': f'Wikipedia: {topic}',
            'domain': domain,
            'heading': c.get('heading', 'Content')
        } for c in chunks_data]
        ids = [f"wiki_{topic}_{i}" for i in range(len(chunks))]
        
        vector_db.add_documents(chunks, metadatas, ids)
        print(f"Successfully added Wikipedia article: {topic}")
    except Exception as e:
        print(f"Error loading from Wikipedia: {e}")

def ingest_arxiv(query: str, max_results: int = 5, domain: str = "research"):
    """Ingest papers from arXiv"""
    loader = DocumentLoader()
    vector_db = get_vector_db()
    
    print(f"Searching arXiv: {query}")
    
    try:
        papers = loader.load_from_arxiv(query, max_results=max_results)
        
        all_chunks = []
        all_metadatas = []
        all_ids = []
        
        for paper in papers:
            abstract = paper.get('abstract', '')
            if abstract:
                chunks_data = loader.chunk_text(abstract)
                
                for j, chunk in enumerate(chunks_data):
                    chunk_id = f"arxiv_{paper['title'][:20].replace(' ', '_')}_{j}"
                    all_ids.append(chunk_id)
                    all_chunks.append(chunk)
                    all_metadatas.append({
                        'source': f"arXiv: {paper['title']}",
                        'domain': domain,
                        'url': paper.get('url', ''),
                        'authors': ', '.join(paper.get('authors', []))
                    })
        
        if all_chunks:
            vector_db.add_documents(all_chunks, all_metadatas, all_ids)
            print(f"Successfully added {len(papers)} papers from arXiv")
    except Exception as e:
        print(f"Error loading from arXiv: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ingest documents into vector database")
    parser.add_argument("--directory", type=str, help="Directory containing documents")
    parser.add_argument("--domain", type=str, default="general", help="Domain name for documents")
    parser.add_argument("--wikipedia", type=str, help="Wikipedia topic to ingest")
    parser.add_argument("--arxiv", type=str, help="arXiv search query")
    parser.add_argument("--arxiv-max", type=int, default=5, help="Max arXiv results")
    
    args = parser.parse_args()
    
    if args.directory:
        ingest_documents(args.directory, args.domain)
    elif args.wikipedia:
        ingest_wikipedia(args.wikipedia, args.domain)
    elif args.arxiv:
        ingest_arxiv(args.arxiv, args.arxiv_max, args.domain)
    else:
        print("Please specify --directory, --wikipedia, or --arxiv")

