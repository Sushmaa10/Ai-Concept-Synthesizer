from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List, Union
import config
import torch
import os

class EmbeddingModel:
    def __init__(self):
        self.model = None
        self._load_model()
    
    def _load_model(self):
        try:
            os.environ['PYTORCH_ENABLE_META_FUNCTIONAL'] = '0'
            os.environ['TORCH_USE_CUDA_DSA'] = '0'
            import torch
            torch.set_default_device('cpu')
            torch.set_default_dtype(torch.float32)
            try:
                self.model = SentenceTransformer(
                    config.EMBEDDING_MODEL,
                    trust_remote_code=True
                )
            except TypeError:
                self.model = SentenceTransformer(config.EMBEDDING_MODEL)
            if hasattr(self.model, '_modules'):
                for module in self.model._modules.values():
                    if hasattr(module, 'to'):
                        try:
                            module.to('cpu')
                        except:
                            pass
        except Exception as e:
            try:
                print(f"Warning: Failed to load {config.EMBEDDING_MODEL}, trying fallback model...")
                fallback_model = "all-MiniLM-L6-v2"
                self.model = SentenceTransformer(fallback_model)
                print(f"Loaded fallback model: {fallback_model}")
            except Exception as e2:
                raise Exception(f"Failed to load embedding model: {e}. Fallback also failed: {e2}")
    
    def embed(self, texts: Union[str, List[str]]) -> np.ndarray:
        if isinstance(texts, str):
            texts = [texts]
        embeddings = self.model.encode(
            texts,
            normalize_embeddings=True,
            show_progress_bar=False
        )
        return embeddings
    
    def embed_query(self, query: str) -> List[float]:
        embedding = self.embed(query)
        return embedding[0].tolist()

_embedding_model = None

def get_embedding_model() -> EmbeddingModel:
    global _embedding_model
    if _embedding_model is None:
        _embedding_model = EmbeddingModel()
    return _embedding_model
