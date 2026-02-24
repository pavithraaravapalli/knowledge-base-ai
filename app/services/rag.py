import os
import json
import numpy as np
import fitz  # PyMuPDF
from flask import current_app
from app import db
from app.models import Document, DocumentChunk
from app.services.ollama import get_embedding


def extract_text(file_path: str) -> str:
    """Extract text from PDF or TXT file"""
    ext = os.path.splitext(file_path)[1].lower()
    
    if ext == '.pdf':
        text = ""
        with fitz.open(file_path) as doc:
            for page in doc:
                text += page.get_text()
        return text
    
    elif ext == '.txt':
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    
    else:
        raise ValueError(f"Unsupported file type: {ext}")


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list:
    """Split text into overlapping chunks"""
    words = text.split()
    chunks = []
    
    i = 0
    while i < len(words):
        chunk = ' '.join(words[i:i + chunk_size])
        chunks.append(chunk)
        i += chunk_size - overlap
    
    return [c for c in chunks if c.strip()]


def process_document(document_id: int, user_id: int):
    """Full pipeline: extract → chunk → embed → store"""
    document = Document.query.get(document_id)
    
    if not document:
        return
    
    try:
        # Step 1: Extract text
        text = extract_text(document.file_path)
        
        if not text.strip():
            document.status = 'failed'
            db.session.commit()
            return
        
        # Step 2: Chunk text
        chunks = chunk_text(text)
        
        # Step 3: Embed each chunk and save
        for i, chunk_content in enumerate(chunks):
            embedding = get_embedding(chunk_content)
            
            chunk = DocumentChunk(
                document_id=document_id,
                user_id=user_id,
                content=chunk_content,
                chunk_index=i
            )
            chunk.set_embedding(embedding)
            db.session.add(chunk)
        
        document.status = 'ready'
        db.session.commit()
        print(f"✅ Processed document {document.filename} — {len(chunks)} chunks")
        
    except Exception as e:
        document.status = 'failed'
        db.session.commit()
        print(f"❌ Failed to process document: {e}")


def cosine_similarity(a: list, b: list) -> float:
    """Compute cosine similarity between two vectors"""
    a, b = np.array(a), np.array(b)
    if np.linalg.norm(a) == 0 or np.linalg.norm(b) == 0:
        return 0.0
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))


def retrieve_relevant_chunks(query: str, user_id: int, top_k: int = 4) -> str:
    """Embed query, find top-k similar chunks for this user"""
    query_embedding = get_embedding(query)
    
    # Load all chunks for this user
    chunks = DocumentChunk.query.filter_by(user_id=user_id).all()
    
    if not chunks:
        return ""
    
    # Score each chunk
    scored = []
    for chunk in chunks:
        chunk_embedding = chunk.get_embedding()
        score = cosine_similarity(query_embedding, chunk_embedding)
        scored.append((score, chunk.content))
    
    # Sort by score descending, take top_k
    scored.sort(key=lambda x: x[0], reverse=True)
    top_chunks = [content for _, content in scored[:top_k]]
    
    return "\n\n---\n\n".join(top_chunks)