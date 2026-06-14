import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(page_title="FabricIQ", layout="wide")

st.title("🧵 FabricIQ – Textile Manufacturing Intelligence System")
st.write("Weaving • Knitting • Dyeing • Finishing Quality Monitoring Dashboard")

# -----------------------------
# DEFECT WEIGHTS (4-Point System)
# -----------------------------
defect_weights = {
    "broken_end": 4,
    "float": 3,
    "reed_mark": 2,
    "tight_end": 2,
    "missing_pick": 3,
    "double_pick": 2,
    "weft_bar": 3,
    "loom_stop_mark": 2,
    "hole": 4,
    "oil_stain": 3,
    "knot": 2,
    "foreign_fibre": 2
}

# -----------------------------
# SIDEBAR NAVIGATION
# -----------------------------
section = st.sidebar.radio(
    "Select Module",
    ["Weaving / Knitting", "Dyeing Process", "Finishing", "Dashboard"]
)

# -----------------------------
# WEAVING / KNITTING MODULE
# -----------------------------
if section == "Weaving / Knitting":
    st.header("🧶 Weaving / Knitting Monitoring")

    machine_id = st.text_input("Machine ID", "Loom-01")
    fabric_length = st.number_input("Fabric Length (meters)", min_value=1, value=100)

    st.subheader("Defect Inputs (counts)")

    defect_counts = {}
    cols = st.columns(3)

    for i, defect in enumerate(defect_weights.keys()):
        defect_counts[defect] = cols[i % 3].number_input(defect, 0, 100, 0)

    total_points = sum(defect_counts[d] * defect_weights[d] for d in defect_counts)
    points_per_100m = (total_points / fabric_length) * 100

    st.subheader("📊 Quality Analysis")

    st.metric("Total 4-Point Defects", total_points)
    st.metric("Defects per 100m", round(points_per_100m, 2))

    # Grade prediction
    if points_per_100m <= 40:
        grade = "A"
    elif points_per_100m <= 80:
        grade = "B"
    elif points_per_100m <= 120:
        grade = "C"
    else:
        grade = "REJECT"

    st.subheader("🏷 Predicted Fabric Grade")
    st.success(f"Grade: {grade}")

    # Pareto chart
    st.subheader("📈 Defect Pareto Analysis")

    df = pd.DataFrame({
        "Defect": list(defect_counts.keys()),
        "Count": list(defect_counts.values())
    }).sort_values(by="Count", ascending=False)

    fig = px.bar(df, x="Defect", y="Count", color="Count", title="Defect Pareto Chart")
    st.plotly_chart(fig, use_container_width=True)

    # Recommendations
    st.subheader("⚙️ Recommendations")

    if defect_counts["broken_end"] > 5:
        st.warning("Increase warp tension stability and inspect yarn quality.")

    if defect_counts["missing_pick"] > 5:
        st.warning("Check weft feeder timing and picking mechanism.")

    if defect_counts["oil_stain"] > 0:
        st.warning("Inspect machine lubrication leakage zones.")

    if grade in ["C", "REJECT"]:
        st.error("Immediate machine stop recommended for inspection.")

# -----------------------------
# DYEING MODULE
# -----------------------------
elif section == "Dyeing Process":
    st.header("🎨 Dyeing Process Monitoring")

    temp_target = st.number_input("Target Temp (°C)", 60)
    temp_actual = st.number_input("Actual Temp (°C)", 60)
    ramp_rate = st.number_input("Temp Ramp Rate (°C/min)", 2.0)

    pH = st.number_input("pH Level", 7.0)
    salt = st.number_input("Salt (g/L)", 50.0)
    alkali = st.number_input("Alkali (g/L)", 10.0)
    exhaustion = st.number_input("Dye Exhaustion %", 70.0)

    st.subheader("📊 Dyeing Analysis")

    temp_dev = temp_actual - temp_target

    if abs(ramp_rate) > 2:
        st.error("Temperature ramp deviation > ±2°C/min detected!")

    if abs(temp_dev) > 2:
        st.warning("Temperature deviation beyond safe limit.")

    # shade risk score (simple heuristic)
    risk = 0
    if pH < 6 or pH > 8:
        risk += 30
    if abs(temp_dev) > 2:
        risk += 25
    if exhaustion < 65:
        risk += 25

    st.metric("Shade Variation Risk Score", f"{risk}/100")

    if risk > 60:
        st.error("High shade variation risk — corrective action required.")
        st.info("Suggested: Add leveling agent 1–2 g/L and stabilize pH.")

# -----------------------------
# FINISHING MODULE
# -----------------------------
elif section == "Finishing":
    st.header("🏭 Finishing Process Monitoring")

    stenter_width = st.number_input("Stenter Width (cm)", 160)
    speed = st.number_input("Speed (m/min)", 30)
    temp = st.number_input("Temperature (°C)", 180)
    overfeed = st.number_input("Overfeed %", 10)

    st.subheader("📊 Finishing Analysis")

    shrinkage_warp = max(0, (overfeed * 0.5) - 2)
    shrinkage_weft = max(0, (overfeed * 0.3) - 1)

    st.write(f"Estimated Warp Shrinkage: **{round(shrinkage_warp,2)}%**")
    st.write(f"Estimated Weft Shrinkage: **{round(shrinkage_weft,2)}%**")

    if abs(overfeed - 10) > 1.5:
        st.error("Overfeed deviation > ±1.5% from recipe target!")

# -----------------------------
# DASHBOARD (SUMMARY)
# -----------------------------
else:
    st.header("📊 FabricIQ Executive Dashboard")

    st.write("Aggregated KPIs will appear here based on process modules.")

    sample_data = pd.DataFrame({
        "Machine": ["Loom-01", "Loom-02", "Loom-03"],
        "Efficiency": [92, 85, 78]
    })

    fig = px.bar(sample_data, x="Machine", y="Efficiency", title="Loom Performance League Table")
    st.plotly_chart(fig, use_container_width=True)

    st.info("Integrate live machine data to enable real-time analytics.")