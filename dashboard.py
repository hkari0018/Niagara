import streamlit as st
import json
import time
from sensor_simulator import multi_protocol_generator
from protocol_manager import ProtocolManager

st.set_page_config(page_title="Niagara Protocol Converter - Simple POC", layout="wide")
st.title("🧠 Niagara Protocol Converter (Multi-Protocol POC)")
st.markdown("Simulating Modbus, BACnet, Zigbee & Custom IoT data → Converted MQTT format")

# --- Initialize ---
converter = ProtocolManager()
if "running" not in st.session_state:
    st.session_state.running = False

# --- Controls ---
col1, col2 = st.columns(2)
with col1:
    start = st.button("▶️ Start Simulation")
with col2:
    stop = st.button("⏹ Stop Simulation")

if start:
    st.session_state.running = True
if stop:
    st.session_state.running = False

# --- Placeholders ---
status = st.empty()
raw_box = st.empty()
converted_box = st.empty()

generator = multi_protocol_generator()

# --- Simulation Loop ---
while st.session_state.running:
    protocol, raw_data = next(generator)
    decoded = converter.process(protocol, raw_data)

    # Display info
    status.markdown(f"### 🌐 Active Protocol: `{protocol.upper()}`")
    raw_box.code(raw_data, language="text")
    converted_box.code(json.dumps(decoded, indent=2), language="json")

    time.sleep(1)

st.info("Click ▶️ Start Simulation to begin live data stream.")
