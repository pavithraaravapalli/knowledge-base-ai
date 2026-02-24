import requests
import json
from flask import current_app

def get_embedding(text: str) -> list:
    """Get embedding vector from Ollama"""
    url = current_app.config['OLLAMA_BASE_URL'] + '/api/embeddings'
    model = current_app.config['OLLAMA_EMBED_MODEL']
    
    response = requests.post(url, json={
        "model": model,
        "prompt": text
    })
    
    if response.status_code == 200:
        return response.json()['embedding']
    else:
        raise Exception(f"Embedding failed: {response.text}")


def generate_response(prompt: str, context: str, chat_history: list) -> str:
    """Generate response from Ollama LLM"""
    url = current_app.config['OLLAMA_BASE_URL'] + '/api/chat'
    model = current_app.config['OLLAMA_LLM_MODEL']

    system_prompt = f"""You are a helpful AI assistant that answers questions based on the user's uploaded documents.
Use the following context from the user's documents to answer the question.
If the answer is not in the context, say "I couldn't find relevant information in your documents."

CONTEXT:
{context}
"""

    messages = [{"role": "system", "content": system_prompt}]
    
    # Add chat history (last 6 messages)
    for msg in chat_history[-6:]:
        messages.append({"role": msg.role, "content": msg.content})
    
    # Add current user message
    messages.append({"role": "user", "content": prompt})

    response = requests.post(url, json={
        "model": model,
        "messages": messages,
        "stream": False
    })

    if response.status_code == 200:
        return response.json()['message']['content']
    else:
        raise Exception(f"LLM failed: {response.text}")
def summarize_document(text: str) -> str:
    """Summarize a document using Ollama LLM"""
    url = current_app.config['OLLAMA_BASE_URL'] + '/api/chat'
    model = current_app.config['OLLAMA_LLM_MODEL']

    # Use first 3000 words to avoid context overflow
    words = text.split()
    trimmed = ' '.join(words[:3000])

    messages = [
        {
            "role": "system",
            "content": "You are a helpful assistant that summarizes documents clearly and concisely."
        },
        {
            "role": "user",
            "content": f"Please summarize the following document in 5-8 bullet points covering the key topics:\n\n{trimmed}"
        }
    ]

    response = requests.post(url, json={
        "model": model,
        "messages": messages,
        "stream": False
    })

    if response.status_code == 200:
        return response.json()['message']['content']
    else:
        raise Exception(f"Summarization failed: {response.text}")