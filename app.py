import streamlit as st
import pandas as pd
import pydeck as pdk
import tempfile
import numpy as np

st.set_page_config(page_title="Traffic Management Dashboard", layout="wide")
st.title("🚦 Advanced Traffic Management System with Real time Analytics")

@st.cache_data
def load_data():
    return pd.read_csv("traffic_data.csv")

data = load_data()

# Determine signal status based on vehicle count
def get_signal_status(count):
    if count > 60:
        return "🔴 RED"
    elif count > 30:
        return "🟡 YELLOW"
    else:
        return "🟢 GREEN"

data["signal_status"] = data["vehicle_count"].apply(get_signal_status)

# Sidebar filters
st.sidebar.header("Filters")
min_vehicles = st.sidebar.slider("Minimum Vehicle Count", 0, 100, 10)
congestion_filter = st.sidebar.selectbox("Congestion Level", ["All"] + data["congestion_level"].unique().tolist())

filtered_data = data[data["vehicle_count"] >= min_vehicles]
if congestion_filter != "All":
    filtered_data = filtered_data[filtered_data["congestion_level"] == congestion_filter]

# Traffic Map
st.subheader("📍 Traffic Locations Map with Signal Status")
st.pydeck_chart(pdk.Deck(
    map_style='mapbox://styles/mapbox/streets-v11',
    initial_view_state=pdk.ViewState(
        latitude=filtered_data["latitude"].mean(),
        longitude=filtered_data["longitude"].mean(),
        zoom=11,
        pitch=50,
    ),
    layers=[
        pdk.Layer(
            "ScatterplotLayer",
            data=filtered_data,
            get_position='[longitude, latitude]',
            get_color='[255, vehicle_count * 2, 0, 160]',
            get_radius='vehicle_count * 5',
            pickable=True,
        ),
    ],
))

# Data Table
st.subheader("📋 Traffic Data with Signal Status")
st.dataframe(filtered_data[["location", "vehicle_count", "congestion_level", "signal_status"]])

# Upload Video for Analysis
st.subheader("🎥 Upload Traffic Video to Predict Congestion Level")
video_file = st.file_uploader("Upload a short traffic video (.mp4, .avi)", type=["mp4", "avi"])

if video_file is not None:
    tfile = tempfile.NamedTemporaryFile(delete=False)
    tfile.write(video_file.read())
    cap = cv2.VideoCapture(tfile.name)

    frame_count = 0
    vehicle_estimates = []

    stframe = st.empty()
    while cap.isOpened() and frame_count < 100:
        ret, frame = cap.read()
        if not ret:
            break
        resized = cv2.resize(frame, (480, 360))
        vehicle_estimate = int(np.random.randint(10, 100))  # Simulated count for demo
        vehicle_estimates.append(vehicle_estimate)
        cv2.putText(resized, f"Estimated Vehicles: {vehicle_estimate}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        stframe.image(resized, channels="BGR")
        frame_count += 1

    cap.release()
    avg_vehicles = int(np.mean(vehicle_estimates))

    if avg_vehicles > 60:
        prediction = "🔴 High Congestion"
    elif avg_vehicles > 30:
        prediction = "🟡 Moderate Congestion"
    else:
        prediction = "🟢 Low Congestion"

    st.success(f"Predicted Traffic Congestion Level: **{prediction}** (Avg Vehicles: {avg_vehicles})")

# Bar Chart
st.subheader("📊 Vehicle Count and Signal Status")
st.bar_chart(filtered_data.set_index("location")["vehicle_count"])
