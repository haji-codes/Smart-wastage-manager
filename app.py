import random
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
import pydeck as pdk

# -------------------------------
# Smart Bin Class
# -------------------------------
class SmartBin:
    def __init__(self, bin_id, lat, lon):
        self.bin_id = bin_id
        self.level = 0
        self.capacity = 100
        self.type = None
        self.lat = lat
        self.lon = lon

    def detect_level(self):
        """Simulate ultrasonic/weight sensor"""
        self.level = random.randint(0, 100)
        return self.level

    def detect_type(self):
        """Simulate waste type detection"""
        types = ["Wet Waste", "Dry Waste", "Plastic"]
        self.type = random.choice(types)
        return self.type

    def status(self):
        """Return current bin status"""
        if self.level >= 90:
            alert = "⚠️ Bin is FULL – needs collection!"
        elif self.level >= 60:
            alert = "🟡 Bin is filling up."
        else:
            alert = "🟢 Bin has space."
        return {
            "Bin ID": self.bin_id,
            "Fill Level": self.level,
            "Waste Type": self.type,
            "Status": alert,
            "lat": self.lat,
            "lon": self.lon
        }

# -------------------------------
# Streamlit Dashboard
# -------------------------------
st.set_page_config(page_title="Smart Waste Management System", layout="wide")
st.title("♻️ Smart Waste Management Prototype 3D")

# Sidebar Navigation
menu = st.sidebar.radio("📂 Navigation", [
    "📘 Training",
    "🚮 Smart Bin Monitoring",
    "🏭 Facilities",
    "📲 Report Waste",
    "🎁 Rewards & Penalties",
    "📜 Logs"
])

# -------------------------------
# 1. Training Module
# -------------------------------
if menu == "📘 Training":
    st.header("Citizen & Worker Training Module")

    st.subheader("Citizen Training")
    st.write("Learn waste segregation, composting, and recycling practices.")
    citizen1 = st.checkbox("I understand Wet, Dry, Hazardous segregation")
    citizen2 = st.checkbox("I know how to make compost at home")
    citizen3 = st.checkbox("I will reuse plastic and reduce waste")

    if citizen1 and citizen2 and citizen3:
        st.success("✅ Training Completed! You are a Green Citizen 🌱")

    st.subheader("Waste Worker Training")
    st.write("Phase-wise training for waste workers on collection, transport, and safety.")
    worker = st.radio("Worker Training Status:", ["Not Started", "In Progress", "Completed"])
    if worker == "Completed":
        st.success("✅ Worker training successfully completed!")

# -------------------------------
# 2. Smart Bin Monitoring
# -------------------------------
elif menu == "🚮 Smart Bin Monitoring":
    st.header("🚮 Smart IoT Bin Monitoring Dashboard")

    # Create bins with coordinates
    bins = [
        SmartBin("Bin-1", 16.8690, 81.7790),
        SmartBin("Bin-2", 16.8700, 81.7800),
        SmartBin("Bin-3", 16.8710, 81.7810)
    ]

    # Session state to store readings
    if "logs" not in st.session_state:
        st.session_state.logs = []

    # Generate readings
    if st.button("🔄 Generate New Readings"):
        for b in bins:
            b.detect_level()
            b.detect_type()
            info = b.status()
            st.session_state.logs.append(info)

            # Alerts
            if "FULL" in info["Status"]:
                st.error(f"🚨 ALERT: {b.bin_id} is FULL! Needs collection.")
            elif "filling up" in info["Status"]:
                st.warning(f"⚠️ {b.bin_id} is filling up ({info['Fill Level']}%).")
            else:
                st.success(f"✅ {b.bin_id} has space ({info['Fill Level']}%).")

    # Display latest bin status
    if st.session_state.logs:
        latest_logs = st.session_state.logs[-len(bins):]
        st.subheader("📊 Latest Bin Status")
        df = pd.DataFrame(latest_logs)
        st.dataframe(df[["Bin ID", "Fill Level", "Waste Type", "Status"]], use_container_width=True)

        # 3D Bin Fill Levels Map (PyDeck)
        st.subheader("🗺 3D Smart Bin Fill Levels")
        bin_map = pd.DataFrame(latest_logs)
        bin_map['level_scaled'] = bin_map['Fill Level']  # elevation
        layer = pdk.Layer(
            "ColumnLayer",
            data=bin_map,
            get_position='[lon, lat]',
            get_elevation='level_scaled',
            elevation_scale=500,
            radius=50,
            get_fill_color="[level_scaled*2.5, 255-level_scaled*2, 50]",
            pickable=True,
            auto_highlight=True
        )
        view_state = pdk.ViewState(
            latitude=16.8690,
            longitude=81.7790,
            zoom=13,
            pitch=50
        )
        r = pdk.Deck(layers=[layer], initial_view_state=view_state, tooltip={"text":"{Bin ID}\nFill: {Fill Level}%"})
        st.pydeck_chart(r)

        # 3D Bar Chart of Waste Type Distribution (Plotly)
        st.subheader("📊 3D Waste Type Distribution")
        waste_counts = pd.DataFrame(latest_logs)["Waste Type"].value_counts().reset_index()
        waste_counts.columns = ["Waste Type", "Count"]
        fig = go.Figure(data=[go.Bar(
            x=waste_counts["Waste Type"],
            y=waste_counts["Count"],
            text=waste_counts["Count"],
            textposition='auto',
            marker=dict(color=['#FF6347','#32CD32','#1E90FF'])
        )])
        fig.update_layout(
            title="3D-Like Waste Type Distribution",
            template="plotly_dark"
        )
        st.plotly_chart(fig, use_container_width=True)

# -------------------------------
# 3. Waste Management Facilities
# -------------------------------
elif menu == "🏭 Facilities":
    st.subheader("🏭 Waste Management Facilities")

    facilities = pd.DataFrame({
        "Facility": [
            "Recycling Center", 
            "Biomethanization Plant", 
            "W-to-E Plant",
            "Yemmiganur Facility",
            "Errakota Facility",
            "St. John's College of Engineering and Technology"
        ],
        "lat": [
            17.385, 17.400, 17.410, 15.7333, 15.6167, 16.8690
        ],
        "lon": [
            78.486, 78.490, 78.495, 77.4833, 77.4000, 81.7790
        ],
        "level": [10, 8, 9, 7, 6, 12]  # 3D column height
    })

    # Table
    st.dataframe(facilities)

    # 3D Map of Facilities (PyDeck)
    layer = pdk.Layer(
        'ColumnLayer',
        data=facilities,
        get_position='[lon, lat]',
        get_elevation='level',
        elevation_scale=500,
        radius=2000,
        get_fill_color='[255, 165, 0, 200]',
        pickable=True,
        auto_highlight=True
    )
    view_state = pdk.ViewState(
        latitude=16.8690,
        longitude=81.7790,
        zoom=5,
        pitch=45
    )
    r = pdk.Deck(layers=[layer], initial_view_state=view_state, tooltip={"text": "{Facility}\nHeight: {level}"})
    st.pydeck_chart(r)

# -------------------------------
# 4. Report Waste (Photo Upload)
# -------------------------------
elif menu == "📲 Report Waste":
    st.header("📲 Report Illegal Dumping or Waste Issue")
    uploaded_file = st.file_uploader("Upload Photo of Dumping Site")
    if uploaded_file:
        st.success("✅ Photo uploaded. Geo-tagged report submitted (simulated).")

# -------------------------------
# 5. Rewards & Penalties
# -------------------------------
elif menu == "🎁 Rewards & Penalties":
    st.header("🎁 Rewards & Penalties")
    reward_points = random.randint(10, 100)
    st.metric("Reward Points", reward_points)
    if random.choice([True, False]):
        st.error("🚫 Penalty: Rs 500 – Waste not segregated at source!")
    else:
        st.success("✅ No penalty. Good job on waste segregation!")

# -------------------------------
# 6. Logs
# -------------------------------
elif menu == "📜 Logs":
    st.header("📜 Historical Data Logs")
    if "logs" in st.session_state and st.session_state.logs:
        st.dataframe(pd.DataFrame(st.session_state.logs))
    else:
        st.info("No logs available yet. Generate Smart Bin readings first.")
