# backend/app/ml/anomaly_detection.py
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from keras.models import Model
from keras.layers import Input, Dense
import numpy as np

def detect_anomalies(df: pd.DataFrame, column: str):
    """Hybrid anomaly detection: IsolationForest + Autoencoder"""

    if column not in df.columns:
        raise ValueError(f"Column {column} not found")

    data = df[[column]].values
    scaler = StandardScaler()
    data_scaled = scaler.fit_transform(data)

    # --- Isolation Forest ---
    iforest = IsolationForest(contamination=0.1, random_state=42)
    df["iforest_score"] = iforest.decision_function(data_scaled)
    df["iforest_anomaly"] = iforest.predict(data_scaled)

    # --- Autoencoder ---
    inp = Input(shape=(1,))
    encoded = Dense(8, activation="relu")(inp)
    decoded = Dense(1, activation="linear")(encoded)
    autoencoder = Model(inp, decoded)
    autoencoder.compile(optimizer="adam", loss="mse")
    autoencoder.fit(data_scaled, data_scaled, epochs=50, batch_size=16, verbose=0)

    recon = autoencoder.predict(data_scaled)
    mse = np.mean(np.power(data_scaled - recon, 2), axis=1)
    threshold = np.percentile(mse, 95)  # dynamic threshold
    df["autoencoder_score"] = mse
    df["autoencoder_anomaly"] = (mse > threshold).astype(int)

    # Combine results
    anomalies = df[(df["iforest_anomaly"] == -1) | (df["autoencoder_anomaly"] == 1)]
    return anomalies.to_dict(orient="records")
