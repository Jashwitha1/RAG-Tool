"""Embedding and indexing module for RAG Tool"""

import os
import logging
import pickle
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Tuple

logger = logging.getLogger(__name__)


class EmbeddingManager:
    """Manages embeddings and FAISS index."""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize embedding manager.
        
        Args:
            model_name: Name of the sentence transformer model
        """
        logger.info(f"Loading embedding model: {model_name}")
        self.embedder = SentenceTransformer(model_name)
        self.index = None
        self.chunks = None
        
    def create_index(self, chunks: List[Dict]) -> Tuple[faiss.IndexFlatL2, np.ndarray]:
        """
        Create FAISS index from chunks.
        
        Args:
            chunks: List of text chunks
            
        Returns:
            Tuple of (index, embeddings)
        """
        self.chunks = chunks
        texts = [c["text"] for c in chunks]
        
        logger.info("Creating embeddings...")
        embeddings = self.embedder.encode(texts, show_progress_bar=True)
        embeddings = np.array(embeddings).astype("float32")
        
        logger.info(f"Embedding dimension: {embeddings.shape[1]}")
        
        # Create FAISS index
        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatL2(dimension)
        self.index.add(embeddings)
        
        logger.info(f"FAISS index created with {self.index.ntotal} vectors")
        
        return self.index, embeddings
    
    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        Search for similar chunks.
        
        Args:
            query: Query string
            top_k: Number of top results
            
        Returns:
            List of relevant chunks
        """
        if self.index is None or self.chunks is None:
            raise ValueError("Index not created. Call create_index() first.")
        
        query_embedding = self.embedder.encode([query])
        query_embedding = np.array(query_embedding).astype("float32")
        
        distances, indices = self.index.search(query_embedding, top_k)
        
        results = []
        for idx in indices[0]:
            if idx < len(self.chunks):
                results.append(self.chunks[idx])
        
        return results
    
    def save_index(self, index_path: str, chunks_path: str):
        """Save FAISS index and chunks."""
        os.makedirs(os.path.dirname(index_path), exist_ok=True)
        
        faiss.write_index(self.index, index_path)
        with open(chunks_path, "wb") as f:
            pickle.dump(self.chunks, f)
        
        logger.info(f"Index saved to {index_path}")
        logger.info(f"Chunks saved to {chunks_path}")
    
    def load_index(self, index_path: str, chunks_path: str):
        """Load FAISS index and chunks."""
        self.index = faiss.read_index(index_path)
        
        with open(chunks_path, "rb") as f:
            self.chunks = pickle.load(f)
        
        logger.info(f"Index loaded from {index_path}")
        logger.info(f"Chunks loaded from {chunks_path}")
