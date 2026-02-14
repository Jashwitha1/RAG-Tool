"""Answer generation module for RAG Tool"""

import subprocess
import logging
from typing import List, Dict

logger = logging.getLogger(__name__)


def generate_answer(query: str, retrieved_chunks: List[Dict], model: str = "mistral", timeout: int = 300) -> str:
    """
    Generate answer using Ollama and retrieved chunks.
    
    Args:
        query: User query
        retrieved_chunks: Retrieved code chunks
        model: Ollama model to use
        timeout: Timeout for Ollama call (default: 300 seconds / 5 minutes)
        
    Returns:
        Generated answer
    """
    context = "\n\n".join([c["text"] for c in retrieved_chunks])
    
    prompt = f"""You are a senior software engineer.
Answer the question using ONLY the context below.
If the answer is not in the context, say "Not found in codebase".

Context:
{context}

Question:
{query}

Answer:"""
    
    try:
        logger.info(f"Generating answer using model: {model}")
        result = subprocess.run(
            ["ollama", "run", model],
            input=prompt,
            text=True,
            capture_output=True,
            timeout=timeout
        )
        
        if result.returncode != 0:
            logger.error(f"Ollama error: {result.stderr}")
            return f"Error: {result.stderr}"
        
        return result.stdout
        
    except subprocess.TimeoutExpired:
        logger.error(f"Ollama call timed out after {timeout} seconds")
        return "Error: Generation timed out. Please try with a shorter query."
    except FileNotFoundError:
        logger.error("Ollama is not installed or not in PATH")
        return "Error: Ollama is not installed. Please install Ollama first."
    except Exception as e:
        logger.error(f"Error generating answer: {e}")
        return f"Error: {str(e)}"
