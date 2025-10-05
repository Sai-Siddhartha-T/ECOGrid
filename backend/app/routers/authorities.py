import os
import pandas as pd
from fastapi import APIRouter, HTTPException
from app.ml.forecasting import forecast_region

router = APIRouter()

DATA_PATH = os.path.join(os.path.dirname(__file__), "../../../datasets/energy_station_data.csv")
stations_df = pd.read_csv(DATA_PATH)

@router.get("/stations")
def get_stations():
    """Return power station details"""
    stations = stations_df[[
        "station_id", "region_code", "energy_generated_MWh", "energy_consumed_MWh",
        "carbon_emissions_kgCO2", "peak_load_MW", "status"
    ]].to_dict(orient="records")
    return {"stations": stations}   # ✅ wrap inside key

@router.get("/regions")
def get_region_summary():
    """Aggregate by region"""
    summary = stations_df.groupby("region_code").agg({
        "energy_generated_MWh": "sum",
        "energy_consumed_MWh": "sum",
        "carbon_emissions_kgCO2": "sum",
        "peak_load_MW": "max"
    }).reset_index().to_dict(orient="records")
    return {"regions": summary}   # ✅ wrap inside key

@router.get("/authorities/forecast/{region_code}")
def forecast_region_api(region_code: str, periods: int = 30):
    """Forecast energy demand for a region using Prophet"""
    try:
        forecast = forecast_region(stations_df, region_code, periods=periods)
        return {"region": region_code, "forecast": forecast}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/heatmap")
def get_heatmap():
    heatmap = stations_df.groupby("region_code").agg({
        "energy_generated_MWh": "mean",
        "energy_consumed_MWh": "mean",
        "carbon_emissions_kgCO2": "mean"
    }).reset_index().to_dict(orient="records")
    return {"heatmap": heatmap}   # ✅ always return list under key

