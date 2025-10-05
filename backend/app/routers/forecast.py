from fastapi import APIRouter
from datetime import datetime, timedelta

router = APIRouter(prefix="/authorities", tags=["Authorities"])

@router.get("/forecast")
def forecast():
    """Return fake 30-day forecast for testing"""
    today = datetime.today()
    data = []
    for i in range(30):
        data.append({
            "ds": (today + timedelta(days=i)).strftime("%Y-%m-%d"),
            "yhat": 100 + i * 5  # simple linear growth
        })
    return {"forecast": data}
