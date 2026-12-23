# ⚡ Smart Grid Energy Load & Peak Demand Forecaster

A modular **CleanTech & Time-Series Machine Learning** control tower built with **Python**, **Scikit-Learn**, **Pandas**, **NumPy**, **Matplotlib**, and **Streamlit**. The platform predicts hourly electricity demand using **cyclical sin/cos encoded Random Forest Regression**, computes **grid reserve margins**, triggers **peak overload alerts**, and estimates **hourly CO₂ emissions intensity**.

---

## ✨ Key Capabilities
- **Cyclical Time-Series Forecasting (`src/load_forecaster.py`):** Encodes `Hour` and `DayOfWeek` using sine/cosine transforms alongside temperature, humidity, and solar generation to predict load (MW) with high R² accuracy.
- **Grid Stability & Emissions Engine (`src/grid_optimizer.py`):** Calculates substation utilization (%), reserve margin (MW), net thermal load, and estimated `tCO₂/hr` emissions with automated dispatch recommendations.
- **Interactive Operations Dashboard:** Test heatwave peaks, midday solar surpluses, or off-peak night loads and explore hourly demand vs. renewable generation curves.

---

## 📂 Project Architecture

```text
smart-grid-energy-load-forecaster/
├── data/
│   ├── __init__.py               # Data package initializer
│   └── grid_generator.py         # Hourly smart-grid load & weather telemetry simulator
├── src/
│   ├── __init__.py               # Core ML & grid analytics 
spackage initializer
│   ├── load_forecaster.py        # Cyclical Random Forest energy load forecaster
│   └── grid_optimizer.py         # Reserve margin, overload risk & CO2 estimator
├── tests/
│   └── test_grid.py              # Automated pytest unit tests
├── app.py                        # Interactive Smart Grid Control Tower dashboard
├── requirements.txt              # Python dependencies
└── README.md                     # Project documentation