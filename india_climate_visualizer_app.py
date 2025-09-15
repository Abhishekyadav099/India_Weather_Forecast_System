import streamlit as st
import pandas as pd
import numpy as np
import pydeck as pdk
import matplotlib.pyplot as plt
import requests
from sklearn.ensemble import RandomForestRegressor

# ------------------------------
# 🔑 API Key
# ------------------------------
api_key = "c19bbfc995c3aa0521d95968fb4df142"

# ------------------------------
# Fetch weather & AQI from OpenWeatherMap
# ------------------------------
def fetch_weather_data(lat, lon):
    try:
        url = f'https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&units=metric&appid={api_key}'
        r = requests.get(url)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.error(f"Error fetching weather: {e}")
        return None

def fetch_aqi_data(lat, lon):
    try:
        url = f'http://api.openweathermap.org/data/2.5/air_pollution?lat={lat}&lon={lon}&appid={api_key}'
        r = requests.get(url)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.error(f"Error fetching AQI: {e}")
        return None

# ------------------------------
# Demo dataset generator
# ------------------------------
def generate_demo_data():
    regions = ["Delhi", "Mumbai", "Chennai", "Kolkata", "Bangalore"]
    lats = [28.61, 19.07, 13.08, 22.57, 12.97]
    lons = [77.23, 72.87, 80.27, 88.36, 77.59]

    data = []
    rng = pd.date_range("2023-01-01", "2023-12-31", freq="D")
    for region, lat, lon in zip(regions, lats, lons):
        for date in rng:
            temp = np.random.normal(30, 5)
            aqi = np.random.randint(50, 200)
            rainfall = np.random.choice([0, 2, 5, 10, 20], p=[0.6, 0.2, 0.1, 0.05, 0.05])
            data.append([region, lat, lon, date, temp, aqi, rainfall])

    df = pd.DataFrame(data, columns=["region", "lat", "lon", "date", "temperature", "aqi", "rainfall"])
    return df

# ------------------------------
# Forecasting
# ------------------------------
def forecast_feature(df, feature="temperature"):
    df = df.reset_index(drop=True)
    df["day"] = np.arange(len(df))

    X = df[["day"]]
    y = df[feature]

    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X, y)

    future_days = np.arange(len(df), len(df) + 7).reshape(-1, 1)
    preds = model.predict(future_days)

    forecast_df = pd.DataFrame({
        "date": pd.date_range(df["date"].iloc[-1] + pd.Timedelta(days=1), periods=7),
        feature: preds
    })
    return forecast_df

# ------------------------------
# Streamlit App
# ------------------------------
st.title("🌍 India Climate Visualizer & Weather Forecast")

# Load dataset
uploaded_file = st.file_uploader("Upload Climate Data (CSV with region, lat, lon, date, temperature, aqi, rainfall)", type="csv")

if uploaded_file:
    df = pd.read_csv(uploaded_file, parse_dates=["date"])
else:
    st.info("No file uploaded. Using demo dataset.")
    df = generate_demo_data()

# Sidebar region selection
regions = df["region"].unique().tolist()
selected_region = st.sidebar.selectbox("Select a Region", regions)

# Filter by region
df_sub = df[df["region"] == selected_region].sort_values("date")

st.subheader(f"📍 Climate Data for {selected_region}")
st.write(df_sub.tail())

# ------------------------------
# Map Visualization
# ------------------------------
st.subheader("🗺️ Location Map")
map_data = df_sub.drop_duplicates(['region']).copy()
map_data['lat'] = map_data['lat'].astype(float)
map_data['lon'] = map_data['lon'].astype(float)

midpoint = (np.average(map_data["lat"]), np.average(map_data["lon"]))
st.pydeck_chart(pdk.Deck(
    initial_view_state=pdk.ViewState(latitude=midpoint[0], longitude=midpoint[1], zoom=4),
    layers=[
        pdk.Layer(
            "ScatterplotLayer",
            data=map_data,
            get_position="[lon, lat]",
            get_radius=50000,
            get_color=[255, 0, 0, 160],
            pickable=True
        )
    ]
))

# ------------------------------
# Time Series Plot
# ------------------------------
st.subheader("📈 Temperature & AQI Trends")
fig, ax1 = plt.subplots(figsize=(8, 4))
ax1.plot(df_sub["date"], df_sub["temperature"], color="tab:red", label="Temperature (°C)")
ax1.set_ylabel("Temperature (°C)", color="tab:red")
ax2 = ax1.twinx()
ax2.plot(df_sub["date"], df_sub["aqi"], color="tab:blue", label="AQI")
ax2.set_ylabel("AQI", color="tab:blue")
st.pyplot(fig)

# ------------------------------
# Forecast
# ------------------------------
st.subheader("🔮 7-Day Forecast")
feature = st.selectbox("Choose feature to forecast", ["temperature", "aqi"])
forecast_df = forecast_feature(df_sub, feature=feature)
st.write(forecast_df)

plt.figure(figsize=(8, 4))
plt.plot(df_sub["date"], df_sub[feature], label="Historical")
plt.plot(forecast_df["date"], forecast_df[feature], label="Forecast", linestyle="--")
plt.legend()
st.pyplot(plt)

# ------------------------------
# Live Weather & AQI
# ------------------------------
st.subheader("🌦️ Live Weather & AQI")
lat, lon = df_sub.iloc[0][["lat", "lon"]]

weather = fetch_weather_data(lat, lon)
aqi_data = fetch_aqi_data(lat, lon)

if weather:
    st.write(f"**Temperature:** {weather['main']['temp']} °C")
    st.write(f"**Humidity:** {weather['main']['humidity']} %")
    st.write(f"**Conditions:** {weather['weather'][0]['description'].title()}")

if aqi_data:
    aqi_value = aqi_data["list"][0]["main"]["aqi"]
    st.write(f"**Air Quality Index (1=Good → 5=Very Poor):** {aqi_value}")

# ------------------------------
# Export option
# ------------------------------
st.download_button(
    label="📥 Download Filtered Data as CSV",
    data=df_sub.to_csv(index=False),
    file_name=f"{selected_region}_climate.csv",
    mime="text/csv",
)
