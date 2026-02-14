"""Configuration settings for RAG Tool"""

import os
from pathlib import Path

# Project directories
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
CONFIG_DIR = PROJECT_ROOT / "config"

# Code loading settings
REPO_PATH = os.getenv("REPO_PATH", ".")
CODE_EXTENSIONS = [".py", ".js", ".ts", ".java", ".cpp", ".c", ".go", ".rs"]

# Chunking settings
CHUNK_SIZE = 250  # Smaller chunks for faster processing
OVERLAP = 50

# Search settings
TOP_K = 3  # Fewer results for faster generation

# Embedding model
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# Ollama settings
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "mistral")
OLLAMA_TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT", "300"))  # 5 minutes

# FAISS index path
FAISS_INDEX_PATH = DATA_DIR / "faiss_index.bin"
CHUNKS_PATH = DATA_DIR / "chunks.pkl"

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
