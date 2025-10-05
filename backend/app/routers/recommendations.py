# backend/app/routers/recommendations.py
import os
import pandas as pd
from fastapi import APIRouter, HTTPException

router = APIRouter()

USER_DATA_PATH = os.path.join(os.path.dirname(__file__), "../../../datasets/Enhanced_User_Dataset_650.csv")
STATION_DATA_PATH = os.path.join(os.path.dirname(__file__), "../../../datasets/energy_station_data.csv")

user_df = pd.read_csv(USER_DATA_PATH)
station_df = pd.read_csv(STATION_DATA_PATH)


@router.get("/users/{user_id}")
def user_recommendations(user_id: str):
    """Provide personalized energy-saving tips for a user"""
    user_data = user_df[user_df["user_id"] == user_id]
    if user_data.empty:
        raise HTTPException(status_code=404, detail="User not found")

    latest = user_data.tail(1).iloc[0]
    tips = []

    # Rule-based tips (later we can use ML)
    if latest["units_consumed_kWh"] > 1000:
        tips.append("Shift 20% of appliance usage to off-peak hours to save up to ₹500/month.")
    if latest["AC_kWh"] > (0.3 * latest["units_consumed_kWh"]):
        tips.append("Your AC is consuming over 30% of total power. Consider servicing or reducing usage.")
    if latest["solar_panel_installed"] == "No":
        tips.append("Installing solar panels could reduce your bill by 15–20%.")

    if not tips:
        tips.append("Your consumption is healthy. Keep monitoring to maintain efficiency.")

    return {"user_id": user_id, "recommendations": tips}


@router.get("/authorities")
def authority_recommendations():
    """Provide grid-level recommendations for authorities"""
    recs = []
    summary = station_df.groupby("region_code").agg({
        "energy_generated_MWh": "sum",
        "energy_consumed_MWh": "sum",
        "peak_load_MW": "max"
    }).reset_index()

    for _, row in summary.iterrows():
        if row["energy_consumed_MWh"] > row["energy_generated_MWh"]:
            recs.append(f"Region {row['region_code']} is demand-heavy. Plan capacity upgrades or encourage demand-side savings.")
        if row["peak_load_MW"] > 250:
            recs.append(f"Region {row['region_code']} peak load exceeds 250 MW. Consider transformer upgrades.")

    if not recs:
        recs.append("Grid is stable. Continue monitoring.")

    return {"recommendations": recs}
