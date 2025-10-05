from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import users, consumption, authorities, predictions, anomalies, recommendations
from app.routers import export, auth
from app.routers import forecast

app = FastAPI()

# ✅ Allow frontend (React at port 3000) to talk to backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # or ["*"] to allow all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(users.router, prefix="/users", tags=["users"])
app.include_router(consumption.router, prefix="/consumption", tags=["Consumption"])
app.include_router(authorities.router, prefix="/authorities", tags=["Authorities"])
app.include_router(predictions.router, prefix="/predictions", tags=["Predictions"])
app.include_router(anomalies.router, prefix="/anomalies", tags=["Anomalies"])
app.include_router(recommendations.router, prefix="/recommendations", tags=["Recommendations"])
app.include_router(export.router, prefix="/export", tags=["Export"])
app.include_router(auth.router, prefix="/auth", tags=["Auth"])
app.include_router(forecast.router)










