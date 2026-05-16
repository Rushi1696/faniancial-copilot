from fastapi import FastAPI
from backend.routes import expenses, ml, rag, upload
from backend.db.database import Base, engine

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Finance Copilot API is running 🚀"}


Base.metadata.create_all(bind=engine)

app.include_router(expenses)
app.include_router(ml)
app.include_router(rag)
app.include_router(upload)