import chromadb
from chromadb.config import Settings
from typing import List, Dict, Optional
import config
from utils.embeddings import get_embedding_model

class VectorDatabase:
    def __init__(self):
        self.client = None
        self.collection = None
        self.embedding_model = get_embedding_model()
        self._initialize_db()
    
    def _initialize_db(self):
        try:
            self.client = chromadb.PersistentClient(
                path=str(config.VECTOR_DB_DIR),
                settings=Settings(anonymized_telemetry=False)
            )
            self.collection = self.client.get_or_create_collection(
                name=config.COLLECTION_NAME,
                metadata={"hnsw:space": "cosine"}
            )
        except Exception as e:
            raise Exception(f"Failed to initialize vector database: {e}")
    
    def add_documents(
        self,
        texts: List[str],
        metadatas: List[Dict],
        ids: Optional[List[str]] = None
    ):
        if len(texts) != len(metadatas):
            raise ValueError("Texts and metadatas must have the same length")
        embeddings = self.embedding_model.embed(texts)
        if ids is None:
            ids = [f"doc_{i}" for i in range(len(texts))]
        self.collection.add(
            embeddings=embeddings.tolist(),
            documents=texts,
            metadatas=metadatas,
            ids=ids
        )
    
    def search(
        self,
        query: str,
        n_results: int = 5,
        filter_metadata: Optional[Dict] = None
    ) -> List[Dict]:
        query_embedding = self.embedding_model.embed_query(query)
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=filter_metadata
        )
        formatted_results = []
        if results['documents'] and len(results['documents'][0]) > 0:
            for i in range(len(results['documents'][0])):
                formatted_results.append({
                    'text': results['documents'][0][i],
                    'metadata': results['metadatas'][0][i],
                    'distance': results['distances'][0][i] if 'distances' in results else None
                })
        return formatted_results
    
    def search_by_domain(
        self,
        query: str,
        domain: str,
        n_results: int = 5
    ) -> List[Dict]:
        return self.search(
            query=query,
            n_results=n_results,
            filter_metadata={"domain": domain} if domain else None
        )
    
    def get_all_domains(self) -> List[str]:
        all_results = self.collection.get()
        domains = set()
        if all_results['metadatas']:
            for metadata in all_results['metadatas']:
                if 'domain' in metadata:
                    domains.add(metadata['domain'])
        return sorted(list(domains))
    
    def delete_domain(self, domain: str) -> int:
        all_results = self.collection.get()
        if not all_results['ids']:
            return 0
        ids_to_delete = []
        for i, metadata in enumerate(all_results['metadatas']):
            if metadata and metadata.get('domain') == domain:
                ids_to_delete.append(all_results['ids'][i])
        if ids_to_delete:
            self.collection.delete(ids=ids_to_delete)
            return len(ids_to_delete)
        return 0
    
    def delete_by_source(self, source: str) -> int:
        all_results = self.collection.get()
        if not all_results['ids']:
            return 0
        ids_to_delete = []
        for i, metadata in enumerate(all_results['metadatas']):
            if metadata and metadata.get('source') == source:
                ids_to_delete.append(all_results['ids'][i])
        if ids_to_delete:
            self.collection.delete(ids=ids_to_delete)
            return len(ids_to_delete)
        return 0
    
    def get_domain_stats(self) -> Dict[str, int]:
        all_results = self.collection.get()
        domain_counts = {}
        if all_results['metadatas']:
            for metadata in all_results['metadatas']:
                if metadata and 'domain' in metadata:
                    domain = metadata['domain']
                    domain_counts[domain] = domain_counts.get(domain, 0) + 1
        return domain_counts

_vector_db = None

def get_vector_db() -> VectorDatabase:
    global _vector_db
    if _vector_db is None:
        _vector_db = VectorDatabase()
    return _vector_db
