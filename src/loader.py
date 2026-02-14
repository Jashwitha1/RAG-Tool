"""Code file loader for RAG Tool"""

import os
import logging
from pathlib import Path
from typing import List, Dict

logger = logging.getLogger(__name__)


def load_code(repo_path: str, extensions: List[str]) -> List[Dict[str, str]]:
    """
    Load code files from a repository.
    
    Args:
        repo_path: Path to the repository
        extensions: List of file extensions to load
        
    Returns:
        List of dictionaries containing file paths and content
    """
    all_files = []
    
    for root, _, files in os.walk(repo_path):
        # Skip hidden directories and common non-source directories
        if any(part.startswith('.') for part in Path(root).parts):
            continue
        if any(skip in root for skip in ['.git', '__pycache__', 'node_modules', 'venv', '.env']):
            continue
            
        for file in files:
            if any(file.endswith(ext) for ext in extensions):
                path = os.path.join(root, file)
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        content = f.read()
                        all_files.append({
                            "path": path,
                            "content": content
                        })
                        logger.info(f"Loaded: {path}")
                except Exception as e:
                    logger.warning(f"Failed to load {path}: {e}")
    
    logger.info(f"Total files loaded: {len(all_files)}")
    return all_files
