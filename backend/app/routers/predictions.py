# backend/app/routers/predictions.py
import os
import pandas as pd
from fastapi import APIRouter, HTTPException

router = APIRouter()

DATA_PATH = os.path.join(os.path.dirname(__file__), "../../../datasets/Enhanced_User_Dataset_650.csv")
df = pd.read_csv(DATA_PATH)

@router.get("/{user_id}")
def predict_next_month(user_id: str):
    """Return predicted next month consumption (if available)"""
    user_data = df[df["user_id"] == user_id]
    if user_data.empty:
        raise HTTPException(status_code=404, detail="User not found")
    
    latest = user_data.dropna(subset=["next_month_consumption_kWh"]).tail(1)
    if latest.empty:
        return {"user_id": user_id, "prediction": None, "note": "No forecast available"}
    
    return {
        "user_id": user_id,
        "prediction": latest["next_month_consumption_kWh"].values[0]
    }
