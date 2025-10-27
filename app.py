import streamlit as st
import firebase_admin
from firebase_admin import credentials, db
from datetime import date

# Firebase setup
cred = credentials.Certificate({
    "type": st.secrets["firebase"]["type"],
    "project_id": st.secrets["firebase"]["project_id"],
    "private_key_id": st.secrets["firebase"]["private_key_id"],
    "private_key": st.secrets["firebase"]["private_key"].replace("\\n", "\n"),
    "client_email": st.secrets["firebase"]["client_email"],
    "client_id": st.secrets["firebase"]["client_id"],
    "token_uri": st.secrets["firebase"]["token_uri"],
})

if not firebase_admin._apps:
    firebase_admin.initialize_app(cred, {
        'databaseURL': st.secrets["firebase"]["databaseURL"]
    })

st.set_page_config(page_title="IoT Device Scheduler", layout="wide")
st.title("💡 IoT Device Scheduler")

ref = db.reference("schedules")

# Function to add schedules
def add_schedules(device_name, count):
    today = date.today()
    schedules = []
    for i in range(count):
        st.markdown(f"**Schedule {i+1}** for {device_name}")
        col1, col2, col3, col4, col5 = st.columns(5)
        with col1:
            schedule_date = st.date_input("Date", today, key=f"{device_name}_date_{i}")
        with col2:
            on_hour = st.selectbox("On Hour", list(range(24)), key=f"{device_name}_onh_{i}")
        with col3:
            on_minute = st.selectbox("On Minute", list(range(60)), key=f"{device_name}_onm_{i}")
        with col4:
            off_hour = st.selectbox("Off Hour", list(range(24)), key=f"{device_name}_offh_{i}")
        with col5:
            off_minute = st.selectbox("Off Minute", list(range(60)), key=f"{device_name}_offm_{i}")
        schedules.append({
            "device": device_name,
            "date": str(schedule_date),
            "on_hour": on_hour,
            "on_minute": on_minute,
            "off_hour": off_hour,
            "off_minute": off_minute
        })
    if st.button(f"Add {device_name} Schedules"):
        for s in schedules:
            ref.push(s)
        st.success(f"✅ Added {count} schedules for {device_name}")

# Two devices layout
col1, col2 = st.columns(2)

with col1:
    st.subheader("🔌 Device 1")
    count1 = st.number_input("Number of schedules for Device 1", 1, 10, 1)
    add_schedules("Device 1", count1)

with col2:
    st.subheader("⚙️ Device 2")
    count2 = st.number_input("Number of schedules for Device 2", 1, 10, 1)
    add_schedules("Device 2", count2)

# Display all schedules
st.markdown("---")
st.subheader("📋 All Saved Schedules")
schedules = ref.get()
if schedules:
    table = []
    for key, value in schedules.items():
        table.append({
            "Device": value.get("device", ""),
            "Date": value.get("date", ""),
            "On Hour": value.get("on_hour", ""),
            "On Minute": value.get("on_minute", ""),
            "Off Hour": value.get("off_hour", ""),
            "Off Minute": value.get("off_minute", ""),
        })
    st.dataframe(table, use_container_width=True)
else:
    st.info("No schedules found.")

# Clear all
if st.button("🗑️ Clear All Schedules"):
    ref.delete()
    st.success("All schedules cleared successfully!")
