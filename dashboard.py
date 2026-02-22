import streamlit as st
import pandas as pd
import plotly.express as px
import time
import os

# Page configuration
st.set_page_config(
    page_title="Smart IoT Energy Monitor",
    page_icon="⚡",
    layout="wide"
)

st.title("⚡ Smart IoT Energy Monitor - Real-time Dashboard")
st.markdown("This dashboard displays real-time energy consumption data processed by **Pathway**.")

# File paths
BUILDING_STATS_FILE = "output_building_stats.csv"
TYPE_STATS_FILE = "output_type_stats.csv"
ALERTS_FILE = "output_alerts.csv"

def load_data(file_path):
    if os.path.exists(file_path) and os.path.getsize(file_path) > 0:
        try:
            # Pathway CSVs might have multiple versions of same key due to retractions (diff column)
            # We want the latest state. 
            df = pd.read_csv(file_path)
            
            # For aggregations, we only care about the rows where the latest 'time' is present
            # and we sum up based on 'diff' to get current state if needed, 
            # but Pathway's csv.write typically outputs the current snapshot for simple reduces.
            # However, since we see 'diff' 1 and -1 in the logs, we should process them.
            
            if 'diff' in df.columns:
                # Group by the natural keys and sum the diffs to see what's currently "active"
                # For this demo, let's just take the latest entries for each group.
                if 'building' in df.columns:
                    return df.sort_values('time').groupby('building').tail(1)
                elif 'device_type' in df.columns:
                    return df.sort_values('time').groupby('device_type').tail(1)
                elif 'sensor_id' in df.columns: # Alerts
                    return df[df['diff'] == 1].sort_values('time', ascending=False)
            return df
        except Exception as e:
            return None
    return None

# Sidebar for controls
st.sidebar.header("Settings")
refresh_rate = st.sidebar.slider("Refresh Rate (seconds)", 1, 10, 2)

# Create placeholders for the UI components
alert_placeholder = st.empty()
col1, col2 = st.columns(2)
building_chart_placeholder = col1.empty()
type_chart_placeholder = col2.empty()
data_table_placeholder = st.empty()

while True:
    # 1. Alerts Section
    alerts_df = load_data(ALERTS_FILE)
    with alert_placeholder.container():
        if alerts_df is not None and not alerts_df.empty:
            st.error(f"🚨 Recent Anomalies ({len(alerts_df)})")
            # Show only top 5 alerts
            for _, row in alerts_df.head(5).iterrows():
                st.warning(f"**{row['timestamp']}**: {row['alert_msg']} (Sensor: {row['sensor_id']} in {row['building']})")
        else:
            st.success("✅ No critical anomalies detected in the last window.")

    # 2. Building Stats Chart
    building_df = load_data(BUILDING_STATS_FILE)
    with building_chart_placeholder.container():
        if building_df is not None and not building_df.empty:
            st.subheader("Average Usage by Building (kW)")
            fig = px.bar(
                building_df, 
                x='building', 
                y='avg_usage',
                color='building',
                text_auto='.2f',
                labels={'avg_usage': 'Avg Consumption (kW)', 'building': 'Building'}
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Waiting for building data...")

    # 3. Device Type Stats Chart
    type_df = load_data(TYPE_STATS_FILE)
    with type_chart_placeholder.container():
        if type_df is not None and not type_df.empty:
            st.subheader("Avg Consumption by Device Type")
            fig = px.pie(
                type_df, 
                values='avg_consumption', 
                names='device_type',
                hole=0.4
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Waiting for device type data...")

    # 4. Raw Data Table
    with data_table_placeholder.container():
        if building_df is not None:
            st.subheader("Current Building Metrics")
            st.dataframe(building_df[['building', 'avg_usage', 'max_usage', 'sensor_count']], use_container_width=True)

    time.sleep(refresh_rate)
