import streamlit as st
import json
import time
from sensor_simulator import multi_protocol_generator
from protocol_manager import ProtocolManager

# Streamlit setup
st.set_page_config(page_title="Niagara Software Protocol Converter - POC", layout="wide")
st.title("🧠 Niagara Software Protocol Converter - Live Sensor POC")

converter = ProtocolManager()

# Session state setup
if "running" not in st.session_state:
    st.session_state.running = False
if "frame_count" not in st.session_state:
    st.session_state.frame_count = 0
if "fault_count" not in st.session_state:
    st.session_state.fault_count = 0

# Controls
col1, col2 = st.columns(2)
with col1:
    start_button = st.button("▶️ Start Simulation")
with col2:
    stop_button = st.button("⏹ Stop Simulation")

if start_button:
    st.session_state.running = True
if stop_button:
    st.session_state.running = False

# Layout placeholders
raw_placeholder = st.empty()
converted_placeholder = st.empty()
network_placeholder = st.empty()
fault_placeholder = st.empty()

generator = multi_protocol_generator()

# Live data loop
while st.session_state.running:
    protocol_name, raw_data = next(generator)
    converted_data = converter.process(protocol_name, raw_data)
    st.session_state.frame_count += 1

    # Extract useful fields safely
    metrics = converted_data.get("data", {}).get("metrics", {})
    meta = converted_data.get("data", {}).get("meta", {})
    fault_flag = metrics.get("fault", False)
    if fault_flag:
        st.session_state.fault_count += 1

    # --- Display raw data ---
    raw_placeholder.markdown(
        f"### 🛰️ Raw Sensor Frame ({protocol_name.upper()})\n```\n{raw_data}\n```"
    )

    # --- Converted JSON ---
    converted_placeholder.markdown(
        f"### 🔄 Converted MQTT Format\n```json\n{json.dumps(converted_data, indent=2)}\n```"
    )

    # --- Fault + Health Section ---
    fault_placeholder.info(
        f"⚙️ **Health Monitor**  \n"
        f"Total Frames: {st.session_state.frame_count}  \n"
        f"Faults Detected: {st.session_state.fault_count}  \n"
        f"Last Fault: {'Yes ⚠️' if fault_flag else 'No ✅'}"
    )

    # --- Network Metadata ---
    if meta:
        network_placeholder.success(
            f"📶 **Network Metadata**  \n"
            f"RSSI: {meta.get('rssi', 'N/A')} dBm  \n"
            f"Latency: {meta.get('latency_ms', 'N/A')} ms  \n"
            f"Manufacturer: {meta.get('manufacturer', 'N/A')}  \n"
            f"Firmware: {meta.get('firmware', 'N/A')}  \n"
            f"Battery: {meta.get('battery', 'N/A')} V"
        )

    time.sleep(2.5)  # Slower refresh for readability
