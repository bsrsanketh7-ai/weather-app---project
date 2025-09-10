import streamlit as st
import requests
import plotly.express as px
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Weather Dashboard", page_icon="⛅", layout="centered")

# Title
st.title("🌦 Weather Dashboard")

# User input
city = st.text_input("Enter city name", "Bengaluru")

# OpenWeather API setup
API_KEY = "YOUR_API_KEY_HERE"  # <-- Replace with your real API key
CURRENT_URL = "http://api.openweathermap.org/data/2.5/weather?"
FORECAST_URL = "http://api.openweathermap.org/data/2.5/forecast?"

# Function to set background theme
def set_background(condition):
    css = ""
    if "clear" in condition:
        css = """body {background: linear-gradient(to right, #fceabb, #f8b500);}"""
    elif "rain" in condition or "thunder" in condition or "drizzle" in condition:
        css = """body {background: linear-gradient(to right, #74ebd5, #ACB6E5);}"""
    elif "cloud" in condition or "mist" in condition or "haze" in condition:
        css = """body {background: linear-gradient(to right, #bdc3c7, #2c3e50);}"""
    elif "snow" in condition:
        css = """body {background: linear-gradient(to right, #e0eafc, #cfdef3);}"""
    else:
        css = """body {background: linear-gradient(to right, #d7d2cc, #304352);}"""

    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)

if st.button("Get Weather"):
    # Current weather
    url = f"{CURRENT_URL}q={city}&appid={API_KEY}&units=metric"
    response = requests.get(url)

    if response.status_code == 200:
        data = response.json()
        main = data["main"]
        wind = data["wind"]
        weather = data["weather"][0]
        condition = weather["description"].lower()

        # Apply background theme
        set_background(condition)

        st.subheader(f"📍 Weather in {city.title()}")
        st.metric("🌡 Temperature (°C)", f"{main['temp']}°C", delta=f"{main['temp_max'] - main['temp_min']}°C (Max-Min)")
        st.write(f"💧 Humidity: {main['humidity']}%")
        st.write(f"🌬 Wind Speed: {wind['speed']} m/s")
        st.write(f"🌥 Condition: {weather['description'].title()}")

        # Show icon for current weather
        icon_code = weather["icon"]
        icon_url = f"http://openweathermap.org/img/wn/{icon_code}@2x.png"
        st.image(icon_url, width=80)

        dt = datetime.fromtimestamp(data["dt"])
        st.caption(f"Last updated: {dt}")

        # Forecast data
        forecast_url = f"{FORECAST_URL}q={city}&appid={API_KEY}&units=metric"
        forecast_response = requests.get(forecast_url)

        if forecast_response.status_code == 200:
            forecast_data = forecast_response.json()

            # Parse into DataFrame
            forecast_list = []
            for item in forecast_data["list"]:
                forecast_list.append({
                    "datetime": datetime.fromtimestamp(item["dt"]),
                    "temperature": item["main"]["temp"],
                    "weather": item["weather"][0]["description"],
                    "icon": item["weather"][0]["icon"]
                })
            df = pd.DataFrame(forecast_list)

            # Plot temperature line chart
            fig = px.line(df, x="datetime", y="temperature", title=f"5-Day Forecast for {city.title()}",
                          labels={"temperature": "Temperature (°C)", "datetime": "Date/Time"})
            st.plotly_chart(fig, use_container_width=True)

            # Show forecast icons in a row
            st.subheader("🗓️ 5-Day Forecast (Icons)")
            cols = st.columns(5)
            for i, col in enumerate(cols):
                if i < len(df):
                    row = df.iloc[i*8]  # roughly one per day
                    icon_url = f"http://openweathermap.org/img/wn/{row['icon']}@2x.png"
                    with col:
                        st.image(icon_url, width=70)
                        st.caption(f"{row['datetime'].strftime('%a')}\n{row['temperature']}°C")
        else:
            st.warning("⚠️ Could not fetch forecast data.")
    else:
        st.error("⚠️ City not found! Please enter a valid city.")
