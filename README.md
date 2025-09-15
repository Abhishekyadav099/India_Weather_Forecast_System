# 🌍 India Climate Visualizer & Weather Forecast

A Streamlit-based data visualization and forecasting app for **climate change, weather, and AQI (Air Quality Index)** across India.  
It lets you upload historical climate datasets or use the built-in demo dataset, visualize climate data on an interactive map, and fetch **live weather & AQI** from OpenWeatherMap.

---

## 🚀 Features
- Upload your own climate dataset (CSV with `region, lat, lon, date, temperature, aqi, rainfall`).
- Interactive **map visualization** of Indian regions using Pydeck.
- Time-series charts for **Temperature & AQI** trends.
- **7-day forecast** using a RandomForest model.
- **Live weather & AQI** integration with [OpenWeatherMap API](https://openweathermap.org/api).
- Export filtered regional data as CSV.

---

## 🛠️ Installation

1. Clone this repository or download the code.
   ```bash
   git clone https://github.com/your-username/india-climate-visualizer.git
   cd india-climate-visualizer
