# backend/app/routers/export.py
import os
import io
import pandas as pd
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

router = APIRouter()

USER_DATA_PATH = os.path.join(os.path.dirname(__file__), "../../../datasets/Enhanced_User_Dataset_650.csv")
STATION_DATA_PATH = os.path.join(os.path.dirname(__file__), "../../../datasets/energy_station_data.csv")

user_df = pd.read_csv(USER_DATA_PATH)
station_df = pd.read_csv(STATION_DATA_PATH)

def to_csv_response(df, filename="report.csv"):
    stream = io.StringIO()
    df.to_csv(stream, index=False)
    response = StreamingResponse(iter([stream.getvalue()]),
                                 media_type="text/csv")
    response.headers["Content-Disposition"] = f"attachment; filename={filename}"
    return response

@router.get("/user/{user_id}")
def export_user(user_id: str):
    data = user_df[user_df["user_id"] == user_id]
    if data.empty:
        raise HTTPException(status_code=404, detail="User not found")
    return to_csv_response(data, f"user_{user_id}_report.csv")

@router.get("/region/{region_code}")
def export_region(region_code: str):
    data = station_df[station_df["region_code"] == region_code]
    if data.empty:
        raise HTTPException(status_code=404, detail="Region not found")
    return to_csv_response(data, f"region_{region_code}_report.csv")
