# Finance Copilot - Complete Project

## Overview
A full-stack AI-powered finance management system with expense tracking, ML categorization, and RAG search.

## Architecture
- **Backend**: FastAPI + SQLAlchemy + SQLite
- **Frontend**: Vanilla JS + HTML
- **ML**: BERT (DistilBERT) for advanced expense categorization with confidence scores
- **RAG**: Sentence Transformers (embeddings) + OpenAI GPT (generation) for AI queries

## Project Structure
```
finance-copilot/
├── backend/
│   ├── main.py
│   ├── db/database.py
│   ├── models/expense.py
│   ├── schemas/expense_schema.py
│   ├── services/expense_service.py
│   └── routes/
│       ├── expenses.py
│       ├── ml.py
│       ├── rag.py
│       └── upload.py
├── frontend/
│   ├── index.html
│   └── app.js
├── ml/
│   └── model.py
├── rag/
│   └── retriever.py
└── DOC/
    └── Sprint-1.md
```

## Setup & Run

### Prerequisites
- Python 3.8+
- Conda environment (or venv)
- OpenAI API key (set as environment variable `OPENAI_API_KEY`)

### Install Dependencies
```bash
pip install fastapi uvicorn sqlalchemy scikit-learn python-multipart pandas pdfplumber openai langchain sentence-transformers transformers torch
```

### Run Backend
```bash
uvicorn backend.main:app --reload
```
- API: http://127.0.0.1:8000
- Docs: http://127.0.0.1:8000/docs

### Run Frontend
Open `frontend/index.html` in browser (or serve with any static server).

## API Endpoints

### Expenses
- `GET /` - Health check
- `POST /expenses` - Add expense
- `GET /expenses` - List expenses
- `GET /expenses/{id}` - Get expense
- `PUT /expenses/{id}` - Update expense
- `DELETE /expenses/{id}` - Delete expense

### ML
- `POST /ml/train` - Train category model
- `POST /ml/predict` - Predict category

## RAG (Enhanced)
- `POST /rag/search` - AI-powered query about expenses (semantic search + LLM generation)
- `POST /rag/update-embeddings` - Refresh embeddings for new expenses

### Upload
- `POST /upload` - Upload CSV/PDF statements

## Usage Examples

### Add Expense
```bash
curl -X POST http://127.0.0.1:8000/expenses \
  -H "Content-Type: application/json" \
  -d '{"title":"Swiggy","amount":250,"category":"Food"}'
```

### Train ML Model
```bash
curl -X POST http://127.0.0.1:8000/ml/train \
  -H "Content-Type: application/json" \
  -d '{"examples":["Swiggy","Uber"],"labels":["Food","Transport"]}'
```

### Predict Category
```bash
curl -X POST http://127.0.0.1:8000/ml/predict \
  -H "Content-Type: application/json" \
  -d '{"title":"Zomato"}'
```

Response includes confidence and probabilities:
```json
{
  "title": "Zomato",
  "category": "Food",
  "confidence": 0.95,
  "probabilities": {"Food": 0.95, "Transport": 0.03, ...}
}
```

### Ask AI about Expenses
```bash
curl -X POST http://127.0.0.1:8000/rag/search \
  -H "Content-Type: application/json" \
  -d '{"query":"How much did I spend on food?"}'
```

## Status
✅ Project complete with full integration:
- Backend CRUD + upload
- ML categorization
- RAG search
- Frontend UI
- Documentation

## Next Steps
- Add authentication
- Improve ML model (e.g., BERT)
- Enhance RAG (embeddings)
- Add charts/visualizations
- Deploy to cloud