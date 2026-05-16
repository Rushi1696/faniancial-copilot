from backend.db.database import SessionLocal
from backend.models.expense import Expense
from sqlalchemy.orm import Session
from sentence_transformers import SentenceTransformer
import numpy as np
import os
import faiss
import hashlib
import time
from typing import List, Dict, Any
from openai import OpenAI

# Initialize models
embedder = SentenceTransformer('all-MiniLM-L6-v2')
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY", "your-api-key-here"))  # Set your API key

# Vector DB setup
dimension = 384  # Dimension for 'all-MiniLM-L6-v2'
index = faiss.IndexFlatIP(dimension)  # Inner product for cosine similarity
expense_texts = []
expense_ids = []
last_update = 0
update_interval = 3600  # Update embeddings every hour

# Caches
response_cache = {}  # Cache for RAG responses
embedding_cache = {}  # Cache for individual embeddings if needed

def get_expense_count():
    """Get current count of expenses"""
    db = SessionLocal()
    try:
        return db.query(Expense).count()
    finally:
        db.close()

def update_embeddings(force=False):
    """Update FAISS index for all expenses with caching"""
    global index, expense_texts, expense_ids, last_update
    current_time = time.time()
    current_count = get_expense_count()

    # Check if update is needed
    if not force and current_time - last_update < update_interval and len(expense_ids) == current_count:
        return

    db = SessionLocal()
    try:
        expenses = db.query(Expense).all()
        if not expenses:
            return

        texts = [f"{e.title} {e.category} amount {e.amount}" for e in expenses]
        embeddings = embedder.encode(texts)

        # Normalize for cosine similarity
        norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
        embeddings = embeddings / norms

        # Rebuild index
        index = faiss.IndexFlatIP(dimension)
        index.add(embeddings.astype('float32'))

        expense_texts = texts
        expense_ids = [e.id for e in expenses]
        last_update = current_time
    finally:
        db.close()

def semantic_search(query: str, top_k=5) -> List[Dict[str, Any]]:
    """Semantic search using FAISS vector DB"""
    update_embeddings()

    if index.ntotal == 0:
        return []

    query_embedding = embedder.encode([query])[0]
    query_embedding = query_embedding / np.linalg.norm(query_embedding)  # Normalize
    query_embedding = query_embedding.reshape(1, -1).astype('float32')

    similarities, indices = index.search(query_embedding, min(top_k, index.ntotal))

    results = []
    for sim, idx in zip(similarities[0], indices[0]):
        if sim > 0.1:  # Threshold
            results.append({
                'id': expense_ids[idx],
                'text': expense_texts[idx],
                'similarity': float(sim)
            })
    return results

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def search_expenses(query: str, limit=10):
    db = SessionLocal()
    try:
        # Fallback to simple search if no embeddings
        return db.query(Expense).filter(Expense.title.ilike(f"%{query}%")).limit(limit).all()
    finally:
        db.close()

def get_prompt_template(context: str, query: str) -> str:
    """Dynamic prompt template"""
    return f"""
You are a financial assistant analyzing expense data.

Based on the following expense data:
{context}

Answer the user's question: {query}

Provide a helpful, concise response about their finances. Include specific amounts and categories when relevant.
"""

def rag_query(query: str) -> Dict[str, Any]:
    """Enhanced RAG: retrieve + generate with caching"""
    # Check cache first
    query_hash = hashlib.md5(query.encode()).hexdigest()
    if query_hash in response_cache:
        cached = response_cache[query_hash]
        if time.time() - cached['timestamp'] < 3600:  # Cache for 1 hour
            return cached['response']

    # Retrieve relevant expenses
    retrieved = semantic_search(query, top_k=3)

    if not retrieved:
        response = {"answer": "No relevant expenses found.", "sources": []}
    else:
        # Prepare context
        context = "\n".join([f"- {item['text']}" for item in retrieved])

        # Generate response with LLM
        prompt = get_prompt_template(context, query)

        try:
            response_obj = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=200,
                temperature=0.1  # Lower temperature for consistency
            )
            answer = response_obj.choices[0].message.content
        except Exception as e:
            answer = f"Error generating response: {str(e)}"

        response = {
            "answer": answer,
            "sources": retrieved
        }

    # Cache the response
    response_cache[query_hash] = {
        'response': response,
        'timestamp': time.time()
    }

    return response
