# 🧠 KnowledgeBase AI

A personal AI-powered knowledge base built with Flask and Ollama. Upload your documents and chat with an AI that answers questions exclusively from your own files.

## ✨ Features

- 📄 Upload PDF and TXT documents
- 🤖 AI-powered chat using RAG (Retrieval Augmented Generation)
- 📝 Auto-summarize documents with one click
- 🔍 Search through chat history
- 🔐 User authentication with hCaptcha
- 👤 User profile management
- 🎨 Rose Gold & Cream elegant UI
- 🔒 Private — each user sees only their own documents

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, Flask |
| Frontend | HTML, CSS, Bootstrap 5 |
| Database | SQLite + SQLAlchemy |
| AI Model | Ollama (llama3.2) |
| Embeddings | Ollama (nomic-embed-text) |
| Auth | Flask-Login + hCaptcha |

## 🚀 How to Run Locally

### 1. Clone the repository
```bash
git clone https://github.com/pavithraaravapalli/knowledge-base-ai
cd knowledge-base
```

### 2. Create virtual environment
```bash
python -m venv venv
venv\Scripts\activate   # Windows
source venv/bin/activate  # Mac/Linux
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Install and setup Ollama
Download from https://ollama.com and pull models:
```bash
ollama pull llama3.2
ollama pull nomic-embed-text
```

### 5. Create `.env` file
```env
SECRET_KEY=your-secret-key
SQLALCHEMY_DATABASE_URI=sqlite:///knowledge_base.db
UPLOAD_FOLDER=uploads
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_LLM_MODEL=llama3.2
OLLAMA_EMBED_MODEL=nomic-embed-text
HCAPTCHA_SITE_KEY=your-hcaptcha-site-key
HCAPTCHA_SECRET_KEY=your-hcaptcha-secret-key
```

### 6. Run the app
```bash
python run.py
```

Visit `http://127.0.0.1:5000`

## 📸 How it Works

1. **Register** for a free account
2. **Upload** your PDF or TXT documents
3. **Chat** with AI — get answers from your own documents
4. **Summarize** any document with one click
5. **Search** through your entire chat history

## 🧠 RAG Pipeline
```
Upload → Extract Text → Chunk (500 words) → Embed (nomic-embed-text)
                                                        ↓
Query → Embed Query → Cosine Similarity Search → Top 4 Chunks
                                                        ↓
                              Build Prompt → Ollama LLM → Answer
```