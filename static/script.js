// File upload handling
const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');

// Drag and drop handlers
uploadArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadArea.classList.add('dragover');
});

uploadArea.addEventListener('dragleave', () => {
    uploadArea.classList.remove('dragover');
});

uploadArea.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadArea.classList.remove('dragover');
    fileInput.files = e.dataTransfer.files;
    handleFileSelect();
});

fileInput.addEventListener('change', handleFileSelect);

function handleFileSelect() {
    if (fileInput.files.length > 0) {
        uploadFiles();
    }
}

function uploadFiles() {
    const formData = new FormData();
    
    // Add all files
    for (let file of fileInput.files) {
        formData.append('files[]', file);
    }

    const statusDiv = document.getElementById('uploadStatus');
    statusDiv.style.display = 'block';
    statusDiv.className = 'status-message loading';
    statusDiv.innerHTML = '<span class="spinner"></span> Uploading and indexing files...';

    fetch('/api/upload', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {
            statusDiv.className = 'status-message success';
            statusDiv.textContent = `✅ ${data.message}`;
            
            // Enable query input
            document.getElementById('queryInput').disabled = false;
            document.getElementById('queryBtn').disabled = false;
            
            // Update status
            updateStatus();
            
            // Clear file input
            fileInput.value = '';
        } else {
            throw new Error(data.error || 'Upload failed');
        }
    })
    .catch(error => {
        statusDiv.className = 'status-message error';
        statusDiv.textContent = `❌ Error: ${error.message}`;
        console.error('Upload error:', error);
    });
}

// Use a local repository path on the server
function useRepoPath() {
    const pathInput = document.getElementById('repoPathInput').value.trim();
    const statusDiv = document.getElementById('uploadStatus');

    if (!pathInput) {
        statusDiv.style.display = 'block';
        statusDiv.className = 'status-message error';
        statusDiv.textContent = 'Please enter a repository path';
        return;
    }

    statusDiv.style.display = 'block';
    statusDiv.className = 'status-message loading';
    statusDiv.innerHTML = '<span class="spinner"></span> Indexing repository...';

    fetch('/api/upload', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ repo_path: pathInput })
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {
            statusDiv.className = 'status-message success';
            statusDiv.textContent = `✅ ${data.message}`;
            document.getElementById('queryInput').disabled = false;
            document.getElementById('queryBtn').disabled = false;
            updateStatus();
        } else {
            throw new Error(data.error || 'Indexing failed');
        }
    })
    .catch(error => {
        statusDiv.className = 'status-message error';
        statusDiv.textContent = `❌ Error: ${error.message}`;
    });
}

function updateStatus() {
    fetch('/api/status')
    .then(response => response.json())
    .then(data => {
        const statusInfo = document.getElementById('statusInfo');
        if (data.status === 'ready') {
            statusInfo.className = 'status-box status-success';
            statusInfo.innerHTML = `
                <p><strong>✅ RAG Tool Ready</strong></p>
                <p>📊 Chunks Indexed: <strong>${data.chunks}</strong></p>
                <p>🤖 Model: <strong>${data.model}</strong></p>
                <p>🧠 Embedding Model: <strong>${data.embedding_model}</strong></p>
            `;
        } else {
            statusInfo.className = 'status-box status-error';
            statusInfo.innerHTML = `
                <p><strong>⚠️ ${data.message}</strong></p>
                <p>📁 Upload code files to get started</p>
            `;
        }
    });
}

function submitQuery() {
    const query = document.getElementById('queryInput').value.trim();
    
    if (!query) {
        showError('Please enter a question');
        return;
    }

    if (query.length > 500) {
        showError('Query is too long (max 500 characters)');
        return;
    }

    const queryBtn = document.getElementById('queryBtn');
    queryBtn.disabled = true;
    queryBtn.textContent = '⏳ Processing...';

    fetch('/api/query', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ query: query })
    })
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            throw new Error(data.error);
        }

        displayResults(data.answer, data.retrieved_files);
        hideError();
    })
    .catch(error => {
        showError(error.message);
    })
    .finally(() => {
        queryBtn.disabled = false;
        queryBtn.textContent = 'Ask Question';
    });
}

function displayResults(answer, files) {
    const resultsSection = document.getElementById('resultsSection');
    const answerText = document.getElementById('answerText');
    const snippetsContainer = document.getElementById('snippetsContainer');

    // Display answer
    answerText.textContent = answer;

    // Display snippets
    snippetsContainer.innerHTML = '';
    if (files && files.length > 0) {
        files.forEach((file, index) => {
            const snippet = document.createElement('div');
            snippet.className = 'snippet';
            snippet.innerHTML = `
                <div class="snippet-file">📄 ${file.file}</div>
                <div class="snippet-code">${escapeHtml(file.snippet)}</div>
            `;
            snippetsContainer.appendChild(snippet);
        });
    } else {
        snippetsContainer.innerHTML = '<p style="color: #999;">No code snippets retrieved</p>';
    }

    resultsSection.style.display = 'block';
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function showError(message) {
    const errorBox = document.getElementById('errorBox');
    errorBox.textContent = message;
    errorBox.style.display = 'block';
    errorBox.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function hideError() {
    document.getElementById('errorBox').style.display = 'none';
}

function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, m => map[m]);
}

// Enter key to submit query
document.getElementById('queryInput').addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && e.ctrlKey) {
        submitQuery();
    }
});

// Initialize on page load
window.addEventListener('load', () => {
    updateStatus();
});
