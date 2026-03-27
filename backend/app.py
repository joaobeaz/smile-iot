import streamlit as st
import time
from mqtt_client import MQTTClient
import pandas as pd

# --- Page Configuration ---
st.set_page_config(
    page_title="SMILE-IoT Real-Time Dashboard",
    page_icon="⚡",
    layout="wide",
)

# --- MQTT Configuration ---
MQTT_BROKER = "mqtt.eclipseprojects.io"  # Using a public test broker
MQTT_PORT = 1883
MQTT_TOPIC = "isep/pesta/smile-iot/energy"

# --- Data Storage ---
if 'data' not in st.session_state:
    st.session_state.data = pd.DataFrame(columns=["timestamp", "power_watts"])

@st.cache_resource
def get_mqtt_client():
    """Initialize and return the MQTT client."""
    client = MQTTClient(broker=MQTT_BROKER, port=MQTT_PORT, topic=MQTT_TOPIC)
    client.start()
    return client

def add_data(new_data):
    """Append new data to the session state DataFrame."""
    try:
        # Assuming data is a single value for power
        power = float(new_data)
        timestamp = pd.to_datetime('now').tz_localize('UTC')
        
        new_row = pd.DataFrame([{
            "timestamp": timestamp,
            "power_watts": power
        }])
        
        st.session_state.data = pd.concat([st.session_state.data, new_row], ignore_index=True)
        
        # Optional: Limit the size of the DataFrame to avoid memory issues
        max_rows = 1000
        if len(st.session_state.data) > max_rows:
            st.session_state.data = st.session_state.data.iloc[-max_rows:]
            
    except (ValueError, TypeError) as e:
        st.warning(f"Could not parse data: {new_data}. Error: {e}")


# --- Main Application ---
st.title("⚡ SMILE-IoT Real-Time Energy Monitor")

# Get the MQTT client
mqtt_client = get_mqtt_client()

st.markdown(f"""
Connected to MQTT Broker: `{MQTT_BROKER}` on topic: `{MQTT_TOPIC}`. 
Waiting for data...
""")

# --- Real-Time Chart ---
placeholder = st.empty()

# Infinite loop to update the dashboard
while True:
    # Check for new data from the queue
    while not mqtt_client.data_queue.empty():
        message = mqtt_client.data_queue.get_nowait()
        add_data(message)

    with placeholder.container():
        if not st.session_state.data.empty:
            # --- KPIs ---
            col1, col2 = st.columns(2)
            
            latest_power = st.session_state.data["power_watts"].iloc[-1]
            avg_power = st.session_state.data["power_watts"].mean()
            
            col1.metric("Latest Power (Watts)", f"{latest_power:.2f} W")
            col2.metric("Average Power (Watts)", f"{avg_power:.2f} W")

            # --- Chart ---
            st.subheader("Power Consumption Over Time")
            
            # Create a chart with a timestamp-based x-axis
            chart_data = st.session_state.data.set_index("timestamp")
            st.line_chart(chart_data["power_watts"])

            # --- Raw Data Table ---
            with st.expander("Show Raw Data"):
                st.dataframe(st.session_state.data.tail(20))
        else:
            st.info("No data received yet. Make sure the ESP32 is publishing data.")

    # Refresh interval
    time.sleep(1)
