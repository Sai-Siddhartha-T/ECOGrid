# backend/app/routers/consumption.py
import os
import pandas as pd
from fastapi import APIRouter, HTTPException

router = APIRouter()

DATA_PATH = os.path.join(os.path.dirname(__file__), "../../../datasets/Enhanced_User_Dataset_650.csv")
bills_df = pd.read_csv(DATA_PATH)

@router.get("/{user_id}")
def get_user_consumption(user_id: str):
    """Return consumption history for a specific user"""
    user_data = bills_df[bills_df["user_id"] == user_id]
    if user_data.empty:
        raise HTTPException(status_code=404, detail=f"No data found for user {user_id}")

    result = user_data[
        ["billing_period_start", "billing_period_end", "units_consumed_kWh",
         "total_bill_amount_INR", "carbon_footprint_kgCO2"]
    ].sort_values("billing_period_start").to_dict(orient="records")
    
    return {"user_id": user_id, "consumption": result}

@router.get("/area/{month}/{area_size}")
def compare_with_area(month: int, area_size: int):
    """Compare average usage by household size (proxy for neighborhood)"""
    area_data = bills_df[bills_df["month"] == month]
    if area_data.empty:
        raise HTTPException(status_code=404, detail="No data found for this month")

    avg_consumption = area_data.groupby("household_size")["units_consumed_kWh"].mean().to_dict()
    return {"month": month, "comparison": avg_consumption}
