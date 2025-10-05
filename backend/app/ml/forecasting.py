from prophet import Prophet

def forecast_region(df, region_code, periods=30):
    region_data = df[df["region_code"] == region_code]
    region_data = region_data.rename(columns={"billing_period_start": "ds", "energy_consumed_MWh": "y"})

    model = Prophet()
    model.fit(region_data[["ds", "y"]])

    future = model.make_future_dataframe(periods=periods)
    forecast = model.predict(future)

    return forecast[["ds", "yhat", "yhat_lower", "yhat_upper"]].tail(periods).to_dict(orient="records")
