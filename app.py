import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from data.grid_generator import generate_grid_telemetry
from src.load_forecaster import EnergyLoadForecaster
from src.grid_optimizer import evaluate_grid_stability

st.set_page_config(page_title="Smart Grid Energy Load Forecaster", page_icon="⚡", layout="wide")


@st.cache_resource
def load_grid_system():
    df = generate_grid_telemetry(days=90, seed=42)
    model = EnergyLoadForecaster(n_estimators=120)
    model.train(df)
    return df, model


grid_df, forecaster = load_grid_system()

st.title("⚡ Smart Grid Energy Load & Peak Demand Forecaster")
st.write("CleanTech **Time-Series ML Control Tower** predicting hourly city electricity load with **cyclical sin/cos Random Forest features**, **peak overload alerts**, and **CO₂ emissions tracking**.")

# Top KPI Row
k1, k2, k3, k4 = st.columns(4)
k1.metric("Forecast R² Score", f"{forecaster.r2_pct}%", "Cyclical RF Model")
k2.metric("Mean Absolute Error", f"{forecaster.mae_mw} MW", "Holdout Split")
k3.metric("Grid Capacity", "1,500 MW", "City Substation")
k4.metric("Historical Samples", f"{len(grid_df):,} hrs", "90-Day Baseline")

st.divider()

tab1, tab2 = st.tabs(["🎛️ Live Load & Stability Simulator", "📈 Grid Demand & Renewable Analytics"])

with tab1:
    c_in, c_out = st.columns([1.05, 1.15])

    with c_in:
        st.subheader("Forecast Conditions")
        preset = st.selectbox("Quick Grid Scenario:", [
            "Heatwave Evening Peak (Critical)",
            "Sunny Midday Solar Surplus",
            "Mild Night Off-Peak"
        ])

        if preset == "Heatwave Evening Peak (Critical)":
            d_hr, d_dow, d_tmp, d_hum, d_sol = 19, 2, 41.0, 48.0, 0.0
        elif preset == "Sunny Midday Solar Surplus":
            d_hr, d_dow, d_tmp, d_hum, d_sol = 13, 3, 33.0, 40.0, 230.0
        else:
            d_hr, d_dow, d_tmp, d_hum, d_sol = 3, 6, 22.0, 68.0, 0.0

        hour = st.slider("Hour of Day (0–23)", 0, 23, d_hr)
        dow = st.selectbox("Day of Week (0=Mon, 6=Sun)", list(range(7)), index=d_dow)
        temp_c = st.slider("Ambient Temperature (°C)", 12.0, 46.0, d_tmp, 0.5)
        humidity = st.slider("Relative Humidity (%)", 20.0, 95.0, d_hum, 1.0)
        solar_mw = st.slider("Active Solar Generation (MW)", 0.0, 280.0, d_sol, 5.0)
        capacity_mw = st.number_input("Total Substation Capacity (MW)", 1000.0, 2500.0, 1500.0, 50.0)

    with c_out:
        st.subheader("Grid Dispatch Verdict")
        pred_mw = forecaster.predict_single_hour(hour, dow, temp_c, humidity, solar_mw)
        res = evaluate_grid_stability(pred_mw, solar_mw, grid_capacity_mw=capacity_mw)

        m1, m2, m3 = st.columns(3)
        m1.metric("Predicted Load", f"{res['predicted_load_mw']:,} MW", f"{res['utilization_pct']}% Capacity")
        m2.metric("Reserve Margin", f"{res['reserve_margin_mw']:,} MW")
        m3.metric("Net Thermal Load", f"{res['net_thermal_mw']:,} MW", f"{res['est_co2_tons_hr']} tCO₂/hr")

        st.progress(int(min(100, res["utilization_pct"])))

        if "CRITICAL" in res["status"]:
            st.error(f"**{res['status']}** — {res['action']}")
        elif "HIGH" in res["status"]:
            st.warning(f"**{res['status']}** — {res['action']}")
        else:
            st.success(f"**{res['status']}** — {res['action']}")

with tab2:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Average Hourly Load vs. Solar Generation")
        hourly_avg = grid_df.groupby("Hour")[["Load_MW", "SolarGen_MW"]].mean()
        fig1, ax1 = plt.subplots(figsize=(5.5, 3.6))
        ax1.plot(hourly_avg.index, hourly_avg["Load_MW"], label="Total Load (MW)", color="#38bdf8", linewidth=2)
        ax1.plot(hourly_avg.index, hourly_avg["SolarGen_MW"], label="Solar Gen (MW)", color="#22c55e", linewidth=2)
        ax1.set_xlabel("Hour of Day")
        ax1.set_ylabel("Megawatts (MW)")
        ax1.legend()
        ax1.spines["top"].set_visible(False)
        ax1.spines["right"].set_visible(False)
        st.pyplot(fig1)

    with c2:
        st.subheader("Temperature vs. Electricity Demand")
        fig2, ax2 = plt.subplots(figsize=(5.5, 3.6))
        sample = grid_df.sample(min(600, len(grid_df)), random_state=42)
        ax2.scatter(sample["Temp_C"], sample["Load_MW"], alpha=0.35, s=12, color="#f59e0b")
        ax2.set_xlabel("Temperature (°C)")
        ax2.set_ylabel("Load (MW)")
        ax2.spines["top"].set_visible(False)
        ax2.spines["right"].set_visible(False)
        st.pyplot(fig2)
        