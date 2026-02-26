import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go
from streamlit_autorefresh import st_autorefresh

# ==============================
# CONFIG
# ==============================
BACKEND_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="KrishiMitra Dashboard",
    layout="wide",
)

st_autorefresh(interval=5000, key="refresh")

# ==============================
# DARK THEME CUSTOM CSS
# ==============================
st.markdown("""
<style>
body {
    background-color: #0E1117;
}
.big-title {
    font-size:28px;
    font-weight:700;
    color:white;
}
.status-badge {
    padding:6px 15px;
    border-radius:20px;
    font-weight:600;
    font-size:14px;
}
.auto { background-color:#1f77b4; color:white; }
.manual { background-color:#ff7f0e; color:white; }

.banner {
    padding:10px;
    border-radius:10px;
    background: linear-gradient(90deg, #00c6ff, #0072ff);
    color:white;
    text-align:center;
    font-weight:600;
    animation: pulse 2s infinite;
}
@keyframes pulse {
  0% { opacity: 0.9; }
  50% { opacity: 1; }
  100% { opacity: 0.9; }
}
</style>
""", unsafe_allow_html=True)

# ==============================
# FETCH DATA
# ==============================
latest = requests.get(f"{BACKEND_URL}/latest").json()
history = requests.get(f"{BACKEND_URL}/history?limit=20").json()

# ==============================
# HEADER
# ==============================
st.markdown('<div class="big-title">🌾 KrishiMitra Smart IoT Control Panel</div>', unsafe_allow_html=True)

mode_response = requests.get(f"{BACKEND_URL}/control/pump/logs")
mode = "AUTO"
if mode_response.status_code == 200 and mode_response.json():
    mode = mode_response.json()[0]["mode"]

badge_class = "auto" if mode == "AUTO" else "manual"
st.markdown(f'<span class="status-badge {badge_class}">Mode: {mode}</span>', unsafe_allow_html=True)

st.markdown('<div class="banner">Live Monitoring Active • System Connected to Cloud DB</div>', unsafe_allow_html=True)

st.divider()

# ==============================
# GAUGE SECTION
# ==============================
def gauge_chart(title, value, min_val, max_val):
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        title={'text': title},
        gauge={
            'axis': {'range': [min_val, max_val]},
            'bar': {'color': "#00ffcc"},
            'bgcolor': "#111",
            'steps': [
                {'range': [min_val, max_val*0.4], 'color': "#ff4d4d"},
                {'range': [max_val*0.4, max_val*0.7], 'color': "#ffa500"},
                {'range': [max_val*0.7, max_val], 'color': "#00cc66"},
            ],
        }
    ))
    fig.update_layout(paper_bgcolor="#0E1117", font={'color': "white"})
    return fig

if latest:
    col1, col2, col3 = st.columns(3)

    with col1:
        st.plotly_chart(gauge_chart("Temperature (°C)", latest["temperature"], 0, 50), use_container_width=True)

    with col2:
        st.plotly_chart(gauge_chart("Humidity (%)", latest["humidity"], 0, 100), use_container_width=True)

    with col3:
        st.plotly_chart(gauge_chart("Soil Moisture", latest["moisture"], 0, 100), use_container_width=True)

st.divider()

# ==============================
# MOISTURE THRESHOLD INDICATOR
# ==============================
st.subheader("🌱 Soil Health Status")

if latest:
    moisture = latest["moisture"]

    if moisture < 40:
        st.error("⚠ Soil Too Dry - Irrigation Required")
    elif 40 <= moisture <= 70:
        st.success("✅ Soil Moisture Optimal")
    else:
        st.warning("💧 Soil Over-Wet - Stop Irrigation")

st.divider()

# ==============================
# TREND GRAPH
# ==============================
st.subheader("📈 Sensor Trends")

if history:
    df = pd.DataFrame(history)[::-1]

    if "created_at" in df.columns:
        df["created_at"] = pd.to_datetime(df["created_at"])
        df.set_index("created_at", inplace=True)

    st.line_chart(df[["temperature", "humidity", "moisture"]])

st.divider()

# ==============================
# CONTROL PANEL
# ==============================
st.subheader("🎛 Control Panel")

col1, col2, col3, col4 = st.columns(4)

with col1:
    if st.button("Pump ON", use_container_width=True):
        requests.post(f"{BACKEND_URL}/control/pump/on")

with col2:
    if st.button("Pump OFF", use_container_width=True):
        requests.post(f"{BACKEND_URL}/control/pump/off")

with col3:
    if st.button("AUTO Mode", use_container_width=True):
        requests.post(f"{BACKEND_URL}/control/mode/auto")

with col4:
    if st.button("MANUAL Mode", use_container_width=True):
        requests.post(f"{BACKEND_URL}/control/mode/manual")

st.caption("KrishiMitra AI • Smart Agriculture Monitoring & Advisory System")