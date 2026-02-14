"""Flask API backend for RAG Tool - Simplified version"""

import os
import sys
import logging
from pathlib import Path

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import tempfile
import shutil

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__, static_folder='static', template_folder='templates')
CORS(app)

# Global state
current_embedding_manager = None
current_repo_path = None
rag_modules = {}


def load_modules():
    """Load RAG modules on demand"""
    global rag_modules
    if not rag_modules:
        from config import (
            EMBEDDING_MODEL, OLLAMA_MODEL, OLLAMA_TIMEOUT, CHUNK_SIZE, OVERLAP, TOP_K, 
            DATA_DIR, FAISS_INDEX_PATH, CHUNKS_PATH
        )
        from loader import load_code
        from chunker import create_chunks
        from embeddings import EmbeddingManager
        from generator import generate_answer
        
        rag_modules = {
            'EMBEDDING_MODEL': EMBEDDING_MODEL,
            'OLLAMA_MODEL': OLLAMA_MODEL,
            'OLLAMA_TIMEOUT': OLLAMA_TIMEOUT,
            'CHUNK_SIZE': CHUNK_SIZE,
            'OVERLAP': OVERLAP,
            'TOP_K': TOP_K,
            'DATA_DIR': DATA_DIR,
            'FAISS_INDEX_PATH': FAISS_INDEX_PATH,
            'CHUNKS_PATH': CHUNKS_PATH,
            'load_code': load_code,
            'create_chunks': create_chunks,
            'EmbeddingManager': EmbeddingManager,
            'generate_answer': generate_answer
        }
    return rag_modules


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/status', methods=['GET'])
def get_status():
    global current_embedding_manager
    mods = load_modules()
    
    if current_embedding_manager is None:
        return jsonify({
            'status': 'not_initialized',
            'message': 'No codebase indexed yet',
            'chunks': 0
        })
    
    return jsonify({
        'status': 'ready',
        'message': 'RAG Ready',
        'chunks': len(current_embedding_manager.chunks) if current_embedding_manager.chunks else 0,
        'model': mods['OLLAMA_MODEL'],
        'embedding_model': mods['EMBEDDING_MODEL']
    })


@app.route('/api/upload', methods=['POST'])
def upload_files():
    global current_embedding_manager, current_repo_path
    mods = load_modules()
    
    try:
        # Support two modes: 1) files uploaded via multipart/form-data, 2) a local repo path provided
        repo_path = None

        # JSON payload may contain a `repo_path`
        if request.is_json:
            body = request.get_json(silent=True) or {}
            repo_path = body.get('repo_path')

        # Form-data may include a repo_path field as well
        if not repo_path:
            repo_path = request.form.get('repo_path')

        files = request.files.getlist('files[]') if 'files[]' in request.files else []

        if repo_path:
            # Use the provided local path (must exist on server)
            if not os.path.exists(repo_path):
                return jsonify({'error': f'Repo path not found: {repo_path}'}), 400
            current_repo_path = repo_path
            logger.info(f"Using local repo path: {repo_path}")
            code_files = mods['load_code'](repo_path, ['.py', '.js', '.ts', '.java', '.cpp', '.c', '.go', '.rs', '.txt'])
        else:
            if not files:
                return jsonify({'error': 'No files provided'}), 400

            temp_dir = tempfile.mkdtemp()
            current_repo_path = temp_dir
            logger.info(f"Created temp dir: {temp_dir}")

            for file in files:
                if file and file.filename:
                    filepath = os.path.join(temp_dir, file.filename)
                    os.makedirs(os.path.dirname(filepath), exist_ok=True)
                    file.save(filepath)
                    logger.info(f"Saved: {file.filename}")

            logger.info("Loading code from uploaded files...")
            code_files = mods['load_code'](temp_dir, ['.py', '.js', '.ts', '.java', '.cpp', '.c', '.go', '.rs', '.txt'])
        
        if not code_files:
            return jsonify({'error': 'No code files found'}), 400
        
        logger.info(f"Creating chunks from {len(code_files)} files...")
        chunks = mods['create_chunks'](code_files, mods['CHUNK_SIZE'], mods['OVERLAP'])
        
        if not chunks:
            return jsonify({'error': 'No chunks created'}), 400
        
        logger.info(f"Creating embeddings...")
        current_embedding_manager = mods['EmbeddingManager'](mods['EMBEDDING_MODEL'])
        current_embedding_manager.create_index(chunks)
        logger.info("Indexing complete!")
        
        return jsonify({
            'status': 'success',
            'message': f'Indexed {len(code_files)} files, {len(chunks)} chunks',
            'files': len(code_files),
            'chunks': len(chunks)
        })
    except Exception as e:
        logger.error(f"Upload error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/query', methods=['POST'])
def process_query():
    global current_embedding_manager
    mods = load_modules()
    
    try:
        if current_embedding_manager is None:
            return jsonify({'error': 'No codebase indexed'}), 400
        
        data = request.get_json()
        user_query = data.get('query', '').strip()
        
        if not user_query:
            return jsonify({'error': 'Empty query'}), 400
        
        if len(user_query) > 500:
            return jsonify({'error': 'Query too long'}), 400
        
        logger.info(f"Query: {user_query[:50]}...")
        
        retrieved = current_embedding_manager.search(user_query, mods['TOP_K'])
        
        if not retrieved:
            return jsonify({
                'answer': 'No relevant code found',
                'retrieved_files': []
            })
        
        answer = mods['generate_answer'](user_query, retrieved, mods['OLLAMA_MODEL'], mods['OLLAMA_TIMEOUT'])
        
        retrieved_files = []
        for chunk in retrieved:
            retrieved_files.append({
                'file': chunk.get('file', 'unknown'),
                'snippet': chunk.get('content', '')[:200] + '...'
            })
        
        return jsonify({
            'answer': answer,
            'retrieved_files': retrieved_files
        })
    except Exception as e:
        logger.error(f"Query error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/reset', methods=['POST'])
def reset_index():
    global current_embedding_manager, current_repo_path
    
    try:
        if current_repo_path and os.path.exists(current_repo_path):
            shutil.rmtree(current_repo_path)
            logger.info(f"Removed: {current_repo_path}")
        
        current_embedding_manager = None
        current_repo_path = None
        
        return jsonify({'status': 'success', 'message': 'Reset complete'})
    except Exception as e:
        logger.error(f"Reset error: {e}")
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    logger.info("Starting RAG Tool on http://127.0.0.1:3000")
    app.run(debug=False, host='127.0.0.1', port=3000)
