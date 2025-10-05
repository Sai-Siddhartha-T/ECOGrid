# backend/app/routers/anomalies.py
import os
import pandas as pd
from fastapi import APIRouter, HTTPException
from app.ml.anomaly_detection import detect_anomalies

router = APIRouter(prefix="/anomalies", tags=["Anomalies"])

# Load datasets
USER_DATA_PATH = os.path.join(os.path.dirname(__file__), "../../../datasets/Enhanced_User_Dataset_650.csv")
STATION_DATA_PATH = os.path.join(os.path.dirname(__file__), "../../../datasets/energy_station_data.csv")

user_df = pd.read_csv(USER_DATA_PATH)
station_df = pd.read_csv(STATION_DATA_PATH)


@router.get("/users/{user_id}")
def user_anomalies(user_id: str):
    """Detect anomalies in a user's electricity consumption"""
    data = user_df[user_df["user_id"] == user_id]
    if data.empty:
        raise HTTPException(status_code=404, detail="User not found")

    anomalies = detect_anomalies(data, "units_consumed_kWh")
    return {"user_id": user_id, "anomalies": anomalies}


@router.get("/stations")
def station_anomalies():
    """Detect anomalies across all stations"""
    anomalies = detect_anomalies(station_df, column="energy_generated_MWh")

    alerts = []
    for a in anomalies:
        severity = "High" if a["score"] < -0.2 else "Medium" if a["score"] < 0 else "Low"
        alerts.append(
            f"⚠️ Station {a['station_id']} anomaly detected "
            f"(Severity: {severity}, Score: {round(a['score'], 3)})"
        )

    if not alerts:
        alerts = ["✅ No anomalies detected across stations. All systems normal."]

    return {"alerts": alerts}


@router.get("/stations/{station_id}")
def station_anomalies_by_id(station_id: str):
    data = station_df[station_df["station_id"] == station_id]
    if data.empty:
        raise HTTPException(status_code=404, detail="Station not found")

    anomalies = detect_anomalies(data, column="energy_generated_MWh")

    # Only keep minimal fields
    clean = [
        {"date": row.get("date") or row.get("timestamp") or i, "value": row["energy_generated_MWh"]}
        for i, row in enumerate(anomalies)
    ]
    return {"station_id": station_id, "anomalies": clean}
