"""Text chunking utility for RAG Tool"""

import logging
from typing import List, Dict

logger = logging.getLogger(__name__)


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 100) -> List[str]:
    """
    Split text into overlapping chunks.
    
    Args:
        text: Text to chunk
        chunk_size: Size of each chunk
        overlap: Overlap between chunks
        
    Returns:
        List of text chunks
    """
    chunks = []
    start = 0
    
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap
    
    return chunks


def create_chunks(files: List[Dict[str, str]], chunk_size: int = 500, overlap: int = 100) -> List[Dict]:
    """
    Create chunks from loaded files.
    
    Args:
        files: List of loaded files
        chunk_size: Size of each chunk
        overlap: Overlap between chunks
        
    Returns:
        List of chunks with metadata
    """
    chunks = []
    
    for file in files:
        for text_chunk in chunk_text(file["content"], chunk_size, overlap):
            chunks.append({
                "text": f"File: {file['path']}\n{text_chunk}",
                "file": file["path"],
                "content": text_chunk
            })
    
    logger.info(f"Total chunks created: {len(chunks)}")
    return chunks
