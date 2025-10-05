import os
import pandas as pd
from fastapi import APIRouter, HTTPException

router = APIRouter()   # ❌ remove prefix here

DATA_PATH = os.path.join(os.path.dirname(__file__), "../../../datasets/Enhanced_User_Dataset_650.csv")
users_df = pd.read_csv(DATA_PATH)

@router.get("/")
def get_users():
    """List all unique users"""
    users = users_df.groupby("user_id").agg({
        "income_level": "first",
        "household_size": "first",
        "house_type": "first",
        "energy_efficiency_score": "last",
        "last_payment_date": "last"
    }).reset_index()
    return users.to_dict(orient="records")

@router.get("/{user_id}")
def get_user(user_id: str):
    """Fetch details of a single user"""
    user_data = users_df[users_df["user_id"] == user_id]
    if user_data.empty:
        raise HTTPException(status_code=404, detail="User not found")
    return user_data.to_dict(orient="records")

@router.get("/{user_id}/benchmark")
def user_benchmark(user_id: str):
    """Compare user consumption vs average in same region"""
    user = users_df[users_df["user_id"] == user_id]
    if user.empty:
        raise HTTPException(status_code=404, detail="User not found")

    region = user.iloc[0]["region_code"]
    avg_region = users_df[users_df["region_code"] == region]["units_consumed_kWh"].mean()
    user_val = user["units_consumed_kWh"].mean()

    return {
        "user_id": user_id,
        "region": region,
        "user_avg": user_val,
        "region_avg": avg_region,
        "difference": user_val - avg_region
    }

@router.get("/{user_id}/carbon")
def user_carbon(user_id: str):
    """Estimate carbon footprint based on kWh -> kg CO2"""
    user = users_df[users_df["user_id"] == user_id]
    if user.empty:
        raise HTTPException(status_code=404, detail="User not found")

    user["carbon_kg"] = user["units_consumed_kWh"] * 0.85
    total = user["carbon_kg"].sum()

    return {"user_id": user_id, "carbon_footprint_kg": total}
