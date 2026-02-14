"""Answer generation module for RAG Tool"""

import os
import subprocess
import logging
from typing import List, Dict

logger = logging.getLogger(__name__)


def generate_answer(query: str, retrieved_chunks: List[Dict], model: str = "mistral", timeout: int = 300) -> str:
    """
    Generate answer using Ollama and retrieved chunks with streaming.
    
    Args:
        query: User query
        retrieved_chunks: Retrieved code chunks
        model: Ollama model to use
        timeout: Timeout for Ollama call (default: 300 seconds / 5 minutes)
        
    Returns:
        Generated answer
    """
    # Limit context to first 1500 chars to speed up responses
    context_parts = []
    total_chars = 0
    MAX_CONTEXT = 1500
    
    for chunk in retrieved_chunks[:3]:  # Limit to 3 chunks max
        chunk_text = chunk.get("content", chunk.get("text", ""))
        # Truncate chunk if needed
        remaining = MAX_CONTEXT - total_chars
        if remaining <= 0:
            break
        if len(chunk_text) > remaining:
            chunk_text = chunk_text[:remaining] + "..."
        context_parts.append(chunk_text)
        total_chars += len(chunk_text)
    
    context = "\n---\n".join(context_parts)
    
    prompt = f"""Answer briefly using only this code context:

{context}

Q: {query}
A:"""
    
    try:
        logger.info(f"Generating answer using model: {model}")
        # Use full path to ollama if available
        ollama_path = "/opt/homebrew/bin/ollama"
        if not os.path.exists(ollama_path):
            ollama_path = "ollama"  # Fallback to PATH

        # Allow lowering CPU priority with `nice` to reduce system load
        nice_level = os.getenv("OLLAMA_NICE", "10")
        call = ["nice", "-n", str(nice_level), ollama_path, "run", model]

        result = subprocess.run(
            call,
            input=prompt,
            text=True,
            capture_output=True,
            timeout=timeout
        )

        if result.returncode != 0:
            logger.error(f"Ollama error: {result.stderr}")
            # fall through to fallback summarizer
        else:
            out = result.stdout.strip()
            if out:
                return out

        # If we reach here, Ollama failed or returned no output — use a lightweight fallback
        logger.warning("Ollama failed or produced no output, using local fallback summary")
        # Simple fallback: concatenate retrieved chunks, trim, and return a short snippet
        combined = "\n---\n".join([c.get("content", c.get("text", "")) for c in retrieved_chunks[:5]])
        if not combined:
            return "No content available to summarize."
        # Return first ~1000 chars as a short 'answer' so UI remains functional
        fallback = combined[:1000]
        if len(combined) > 1000:
            fallback += "..."
        return "Fallback summary (no LLM):\n" + fallback
        
    except subprocess.TimeoutExpired:
        logger.error(f"Ollama call timed out after {timeout} seconds")
        return "Timeout: Could not generate answer in time. Try a simpler question."
    except FileNotFoundError:
        logger.error("Ollama is not installed or not in PATH")
        return "Error: Ollama not found. Install Ollama from https://ollama.ai"
    except Exception as e:
        logger.error(f"Error generating answer: {e}")
        return f"Error: {str(e)}"
