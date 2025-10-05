import streamlit as st
import pandas as pd
import os
import time
from datetime import datetime
from streamlit_autorefresh import st_autorefresh

# -------------------------------
# Get today's date and timestamp
# -------------------------------
ts = time.time()
date = datetime.fromtimestamp(ts).strftime("%d-%m-%Y")
timestamp = datetime.fromtimestamp(ts).strftime("%H:%M:%S")

# -------------------------------
# Auto-refresh every 2 seconds
# -------------------------------
count = st_autorefresh(interval=2000, limit=100, key="attendance_autorefresh")

# -------------------------------
# Title and Info
# -------------------------------
st.set_page_config(page_title="Attendance Viewer", layout="centered")
st.title("📋 Today's Attendance Viewer")
st.write(f"📅 **Date:** {date}")
st.write(f"⏱️ **Timestamp:** {timestamp}")

# -------------------------------
# File Path Setup
# -------------------------------
base_dir = os.path.dirname(os.path.abspath(__file__))
attendance_dir = os.path.join(base_dir, "Attendance")
filename = f"Attendance_{date}.csv"
filepath = os.path.join(attendance_dir, filename)

# Show path being searched (debug info)
st.write("📁 **Looking for file at:**", filepath)

# -------------------------------
# Attendance File Check
# -------------------------------
if os.path.exists(filepath):
    try:
        df = pd.read_csv(filepath)

        if not df.empty:
            st.success(f"✅ Attendance for {date}")
            st.dataframe(df)
            st.write(f"🧮 **Total Entries:** {df.shape[0]}")
        else:
            st.warning("⚠️ Attendance file is empty.")
    except Exception as e:
        st.error("❌ Error reading CSV file.")
        st.exception(e)
else:
    st.error(f"🚫 Attendance file for today ({filename}) not found.")
    st.info("Make sure attendance is being recorded or try again later.")

# -------------------------------
# Footer
# -------------------------------
st.markdown("---")
st.caption("Powered by Face Recognition System | © 2025")
