import streamlit as st
import requests
import datetime
import plotly.express as px

st.set_page_config(page_title="Weather Dashboard", page_icon="⛅", layout="centered")

st.title("⛅ Weather Dashboard")
st.write("Search any city and view yesterday, today, and tomorrow weather.")

# -----------------------------
# Geocoding Function
# -----------------------------
def get_coordinates(city):
    url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1"
    r = requests.get(url).json()

    if "results" not in r:
        return None, None

    result = r["results"][0]
    return result["latitude"], result["longitude"]


# -----------------------------
# Weather Function
# -----------------------------
def get_weather(lat, lon):
    url = (
        "https://api.open-meteo.com/v1/forecast?"
        f"latitude={lat}&longitude={lon}&hourly=temperature_2m&timezone=auto&"
        "past_days=1&forecast_days=2"
    )
    return requests.get(url).json()


# -----------------------------
# User Input
# -----------------------------
city = st.text_input("🏙 Enter a city:", "Tunis")

if st.button("Search Weather"):
    lat, lon = get_coordinates(city)

    if lat is None:
        st.error("City not found. Try another one.")
    else:
        data = get_weather(lat, lon)

        hourly_temp = data["hourly"]["temperature_2m"]
        hourly_time = data["hourly"]["time"]

        df = {
            "time": hourly_time,
            "temperature": hourly_temp
        }

        import pandas as pd
        df = pd.DataFrame(df)

        # Convert time to datetime
        df["time"] = pd.to_datetime(df["time"])
        df["date"] = df["time"].dt.date

        today = datetime.date.today()
        yesterday = today - datetime.timedelta(days=1)
        tomorrow = today + datetime.timedelta(days=1)

        st.subheader(f"📍 Weather in {city}")

        # -----------------------------
        # SHOW WEATHER CARDS
        # -----------------------------
        def show_weather_card(day, label):
            day_data = df[df["date"] == day]
            if not day_data.empty:
                temp_now = round(day_data["temperature"].mean(), 1)
                st.metric(label, f"{temp_now}°C")

        col1, col2, col3 = st.columns(3)

        with col1:
            show_weather_card(yesterday, "🌙 Yesterday")

        with col2:
            show_weather_card(today, "☀ Today")

        with col3:
            show_weather_card(tomorrow, "🌤 Tomorrow")

        # -----------------------------
        # CHART
        # -----------------------------
        st.subheader("📊 Temperature Variation")
        fig = px.line(df, x="time", y="temperature", title="Hourly Temperature")
        st.plotly_chart(fig, use_container_width=True)

        st.success("Weather data loaded successfully!")
