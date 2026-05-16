from fastapi import APIRouter
from pydantic import BaseModel
from ml.model import ExpenseCategoryModel
import numpy as np

router = APIRouter(prefix="/ml")

model = ExpenseCategoryModel()

class TrainRequest(BaseModel):
    examples: list[str]
    labels: list[str]

class PredictRequest(BaseModel):
    title: str

@router.post("/train")
def model_train(body: TrainRequest):
    model.fit(body.examples, body.labels)
    return {"status": "trained", "samples": len(body.examples)}

@router.post("/predict")
def model_predict(body: PredictRequest):
    try:
        category = model.predict(body.title)
        proba = model.predict_proba(body.title)
        confidence = np.max(proba)
        return {
            "title": body.title,
            "category": category,
            "confidence": float(confidence),
            "probabilities": {label: float(prob) for label, prob in zip(model.label_encoder.classes_, proba)}
        }
    except ValueError as e:
        return {"error": str(e)}
