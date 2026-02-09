import os
import numpy as np
import faiss
import subprocess
from sentence_transformers import SentenceTransformer
REPO_PATH = "."          
CODE_EXTENSIONS = [".py"]
CHUNK_SIZE = 500
OVERLAP = 100
TOP_K = 5
OLLAMA_MODEL = "mistral"

def load_code(repo_path):
    all_files = []
    for root, _, files in os.walk(repo_path):
        for file in files:
            if any(file.endswith(ext) for ext in CODE_EXTENSIONS):
                path = os.path.join(root, file)
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        all_files.append({
                            "path": path,
                            "content": f.read()
                        })
                except:
                    pass
    return all_files
def chunk_text(text, chunk_size=CHUNK_SIZE, overlap=OVERLAP):
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks
files = load_code(REPO_PATH)

chunks = []
for file in files:
    for c in chunk_text(file["content"]):
        chunks.append({
            "text": f"File: {file['path']}\n{c}",
            "file": file["path"]
        })

print(f"Total chunks created: {len(chunks)}")
print("Loading embedding model...")
embedder = SentenceTransformer("all-MiniLM-L6-v2")

texts = [c["text"] for c in chunks]
embeddings = embedder.encode(texts, show_progress_bar=True)
dimension = embeddings.shape[1]
index = faiss.IndexFlatL2(dimension)
index.add(np.array(embeddings).astype("float32"))
print("FAISS index size:", index.ntotal)
def search_codebase(query, top_k=TOP_K):
    query_embedding = embedder.encode([query])
    distances, indices = index.search(
        np.array(query_embedding).astype("float32"),
        top_k
    )
    results = []
    for idx in indices[0]:
        results.append(chunks[idx])
    return results
def generate_answer(query, retrieved_chunks):
    context = "\n\n".join([c["text"] for c in retrieved_chunks])

    prompt = f"""
You are a senior software engineer.
Answer the question using ONLY the context below.
If the answer is not in the context, say "Not found in codebase".

Context:
{context}

Question:
{query}

Answer:
"""

    result = subprocess.run(
        ["ollama", "run", OLLAMA_MODEL],
        input=prompt,
        text=True,
        capture_output=True
    )

    return result.stdout
if __name__ == "__main__":
    print("\nCodebase RAG is ready 🚀")
    print("Type 'exit' to quit\n")

    while True:
        query = input("Ask about the codebase: ")
        if query.lower() == "exit":
            break

        retrieved = search_codebase(query)
        answer = generate_answer(query, retrieved)

        print("\n--- ANSWER ---")
        print(answer)
        print("-" * 50)
