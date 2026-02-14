"""Main RAG Tool application"""

import sys
import logging
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from config import (
    REPO_PATH, CODE_EXTENSIONS, CHUNK_SIZE, OVERLAP, TOP_K,
    EMBEDDING_MODEL, OLLAMA_MODEL, OLLAMA_TIMEOUT, FAISS_INDEX_PATH, CHUNKS_PATH,
    LOG_LEVEL, DATA_DIR
)
from loader import load_code
from chunker import create_chunks
from embeddings import EmbeddingManager
from generator import generate_answer

# Configure logging
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def initialize_rag():
    """Initialize RAG system."""
    logger.info("Initializing RAG Tool...")
    
    # Create data directory if it doesn't exist
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    
    # Check if index exists
    if FAISS_INDEX_PATH.exists() and CHUNKS_PATH.exists():
        logger.info("Loading existing FAISS index...")
        embedding_manager = EmbeddingManager(EMBEDDING_MODEL)
        embedding_manager.load_index(str(FAISS_INDEX_PATH), str(CHUNKS_PATH))
        return embedding_manager
    
    # Create new index
    logger.info("Creating new FAISS index...")
    files = load_code(REPO_PATH, CODE_EXTENSIONS)
    
    if not files:
        logger.warning("No code files found!")
        return None
    
    chunks = create_chunks(files, CHUNK_SIZE, OVERLAP)
    
    if not chunks:
        logger.warning("No chunks created!")
        return None
    
    embedding_manager = EmbeddingManager(EMBEDDING_MODEL)
    embedding_manager.create_index(chunks)
    embedding_manager.save_index(str(FAISS_INDEX_PATH), str(CHUNKS_PATH))
    
    logger.info("RAG system initialized successfully!")
    return embedding_manager


def main():
    """Main application loop."""
    embedding_manager = initialize_rag()
    
    if embedding_manager is None:
        logger.error("Failed to initialize RAG system")
        return
    
    print("\n" + "="*60)
    print("🚀 Codebase RAG Tool Ready")
    print("="*60)
    print(f"Model: {OLLAMA_MODEL}")
    print(f"Repository: {REPO_PATH}")
    print(f"Chunks indexed: {len(embedding_manager.chunks)}")
    print("Type 'exit' to quit\n")
    
    while True:
        try:
            query = input("📝 Ask about the codebase: ").strip()
            
            if not query:
                continue
                
            if query.lower() == "exit":
                print("Goodbye! 👋")
                break
            
            # Search
            print("\n🔍 Searching codebase...")
            retrieved = embedding_manager.search(query, TOP_K)
            
            if not retrieved:
                print("❌ No relevant code found")
                continue
            
            # Generate answer
            print("\n⏳ Generating answer...")
            answer = generate_answer(query, retrieved, OLLAMA_MODEL, OLLAMA_TIMEOUT)
            
            print("\n" + "-"*60)
            print("📌 ANSWER:")
            print("-"*60)
            print(answer)
            print("-"*60 + "\n")
            
        except KeyboardInterrupt:
            print("\n\nGoodbye! 👋")
            break
        except Exception as e:
            logger.error(f"Error: {e}")
            print(f"❌ Error: {e}\n")


if __name__ == "__main__":
    main()
