from fastapi import APIRouter, UploadFile, File, Depends
from sqlalchemy.orm import Session
from backend.db.database import SessionLocal
from backend.services.expense_service import create_expense, categorize_expense
from backend.Service.parser import parse_csv, parse_pdf

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/upload")
def upload_file(file: UploadFile = File(...), db: Session = Depends(get_db)):

    filename = file.filename.lower()

    # Detect file type
    if filename.endswith(".csv"):
        transactions = parse_csv(file.file)

    elif filename.endswith(".pdf"):
        transactions = parse_pdf(file.file)

    else:
        return {"error": "Unsupported file format"}

    results = []

    for txn in transactions:
        title = txn["title"]

        data = {
            "title": title,
            "amount": txn["amount"],
            "category": categorize_expense(title)
        }

        expense = create_expense(db, data)
        results.append(expense)

    return {
        "message": "File processed successfully",
        "transactions_added": len(results)
    }