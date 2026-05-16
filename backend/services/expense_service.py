from sqlalchemy.orm import Session
from backend.models.expense import Expense
from ml.model import ExpenseCategoryModel

CATEGORY_DEFAULT = "Uncategorized"

# Global model instance (in production, load from disk)
model = ExpenseCategoryModel()

def categorize_expense(title: str) -> str:
    title_lower = title.lower()
    if "food" in title_lower or "swiggy" in title_lower or "uber eats" in title_lower:
        return "Food"
    if "rent" in title_lower or "mortgage" in title_lower:
        return "Housing"
    if "salary" in title_lower or "payroll" in title_lower:
        return "Income"
    if "uber" in title_lower or "lyft" in title_lower or "taxi" in title_lower:
        return "Transport"
    return CATEGORY_DEFAULT

def categorize_expense_ml(title: str) -> str:
    if model.is_trained:
        try:
            return model.predict(title)
        except:
            pass
    return categorize_expense(title)  # fallback to rules

def create_expense(db: Session, data):
    if hasattr(data, "dict"):
        payload = data.dict()
    else:
        payload = data

    if payload.get("category") is None:
        payload["category"] = categorize_expense_ml(payload.get("title", ""))

    expense = Expense(**payload)
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return expense

def get_expenses(db: Session):
    return db.query(Expense).all()

def get_expense(db: Session, expense_id: int):
    return db.query(Expense).filter(Expense.id == expense_id).first()

def update_expense(db: Session, expense_id: int, data):
    expense = get_expense(db, expense_id)
    if not expense:
        return None

    payload = data.dict(exclude_unset=True)

    for key, value in payload.items():
        setattr(expense, key, value)

    db.commit()
    db.refresh(expense)
    return expense

def delete_expense(db: Session, expense_id: int):
    expense = get_expense(db, expense_id)
    if not expense:
        return False

    db.delete(expense)
    db.commit()
    return True