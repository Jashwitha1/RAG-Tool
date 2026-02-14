# RAG Tool - Retrieval Augmented Generation for Code Analysis

A powerful tool that uses semantic search and Ollama to ask questions about your codebase.

## Features

- 📚 **Code Indexing**: Automatically loads and chunks code files from your repository
- 🔍 **Semantic Search**: Uses sentence-transformers for intelligent code similarity search
- 🤖 **AI-Powered Answers**: Leverages Ollama LLM to generate contextual answers
- 💾 **FAISS Indexing**: Fast similarity search with FAISS vector database
- 🎯 **Multi-language Support**: Handles Python, JavaScript, TypeScript, Java, C++, and more

## Project Structure

```
RAG-Tool/
├── src/
│   ├── __init__.py
│   ├── config.py          # Configuration settings
│   ├── loader.py          # Code file loader
│   ├── chunker.py         # Text chunking utility
│   ├── embeddings.py      # Embedding and FAISS indexing
│   ├── generator.py       # Answer generation
│   └── main.py            # Main application
├── config/                # Configuration files
├── data/                  # Data storage (indexes, embeddings)
├── requirements.txt       # Python dependencies
├── .gitignore            # Git ignore rules
└── README.md             # This file
```

## Installation

### Prerequisites

- Python 3.8+
- [Ollama](https://ollama.ai/) installed and running
- Git

### Setup

1. **Clone the repository:**
   ```bash
   cd /Users/sud/Downloads/code/RAG-Tool
   ```

2. **Create and activate virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Ensure Ollama is running:**
   ```bash
   ollama serve
   ```
   
   In another terminal, pull a model:
   ```bash
   ollama pull mistral  # Default model
   ```

## Usage

### Basic Usage

Run the interactive RAG tool:

```bash
python src/main.py
```

Then ask questions about your codebase:

```
📝 Ask about the codebase: How does the authentication work?
🔍 Searching codebase...
⏳ Generating answer...

📌 ANSWER:
[AI-generated answer based on your code]
```

### Configuration

Edit environment variables to customize behavior:

```bash
export REPO_PATH="."                    # Repository to analyze (default: current directory)
export OLLAMA_MODEL="mistral"          # LLM model to use (default: mistral)
export LOG_LEVEL="INFO"                # Logging level
```

Or create a `.env` file:

```env
REPO_PATH=.
OLLAMA_MODEL=mistral
LOG_LEVEL=INFO
```

## How It Works

1. **Code Loading**: Scans repository for source code files
2. **Chunking**: Splits code into overlapping chunks for better context
3. **Embedding**: Creates vector embeddings using sentence-transformers
4. **Indexing**: Stores embeddings in FAISS for fast retrieval
5. **Search**: Finds most relevant code chunks for user queries
6. **Generation**: Uses Ollama LLM to generate answers based on retrieved context

## Configuration Details

### Chunk Settings
- `CHUNK_SIZE`: Size of each text chunk (default: 500 characters)
- `OVERLAP`: Overlap between chunks (default: 100 characters)

### Search Settings
- `TOP_K`: Number of relevant chunks to retrieve (default: 5)

### Models
- `EMBEDDING_MODEL`: Sentence-transformers model for embeddings (default: all-MiniLM-L6-v2)
- `OLLAMA_MODEL`: LLM for answer generation (default: mistral)

## Supported File Types

- Python (.py)
- JavaScript (.js)
- TypeScript (.ts)
- Java (.java)
- C++ (.cpp)
- C (.c)
- Go (.go)
- Rust (.rs)

Add more extensions in `src/config.py` under `CODE_EXTENSIONS`.

## Troubleshooting

### "Ollama is not installed or not in PATH"
- Ensure Ollama is installed: https://ollama.ai/
- Verify it's in your PATH: `which ollama`

### "Connection refused" when connecting to Ollama
- Start Ollama: `ollama serve`
- Check if it's running on localhost:11434

### Low quality answers
- Try a different Ollama model: `ollama pull neural-chat`
- Increase TOP_K to retrieve more context
- Ensure chunks have sufficient overlap

### Performance issues
- Reduce CHUNK_SIZE for faster indexing
- Use a smaller embedding model
- Exclude large directories in REPO_PATH

## Performance Tips

- **First run**: Creates FAISS index (one-time, can take time)
- **Subsequent runs**: Loads cached index (fast)
- **Memory**: Consider available RAM when indexing large codebases

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit issues and pull requests.

---

**Made with ❤️ for developers**
