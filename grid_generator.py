import numpy as np
import pandas as pd


def generate_grid_telemetry(days: int = 90, seed: int = 42) -> pd.DataFrame:
    """Generates realistic hourly smart-grid electricity demand and weather telemetry."""
    rng = np.random.default_rng(seed)
    hours_total = days * 24

    timestamps = pd.date_range(end=pd.Timestamp.today().floor("h"), periods=hours_total, freq="h")
    hour = timestamps.hour.values
    dow = timestamps.dayofweek.values
    is_weekend = (dow >= 5).astype(int)

    # Temperature cycle (cooler nights, hot afternoons)
    temp_c = 28.0 + 7.5 * np.sin(2 * np.pi * (hour - 9) / 24.0) + rng.normal(0, 2.2, size=hours_total)
    temp_c = np.clip(temp_c, 12.0, 46.0)
    humidity_pct = np.clip(58.0 - 1.2 * (temp_c - 28.0) + rng.normal(0, 8.0, size=hours_total), 20.0, 95.0)

    # Dual-peak daily demand curve (morning ramp + evening residential/AC peak)
    daily_profile = 180.0 * np.sin(2 * np.pi * (hour - 8) / 24.0) + 95.0 * np.sin(4 * np.pi * (hour - 17) / 24.0)
    cooling_load = np.maximum(0.0, temp_c - 24.0) * 26.0
    industrial_base = np.where(is_weekend == 1, -110.0, 85.0)

    load_mw = 850.0 + daily_profile + cooling_load + industrial_base + rng.normal(0, 28.0, size=hours_total)
    load_mw = np.clip(load_mw, 420.0, 1850.0)

    # Daytime solar contribution (MW)
    solar_mw = np.maximum(0.0, 240.0 * np.sin(np.pi * (hour - 6) / 12.0)) * np.where((hour >= 6) & (hour <= 18), 1.0, 0.0)
    solar_mw = np.clip(solar_mw + rng.normal(0, 15.0, size=hours_total), 0.0, 280.0)

    return pd.DataFrame({
        "Timestamp": timestamps,
        "Hour": hour,
        "DayOfWeek": dow,
        "IsWeekend": is_weekend,
        "Temp_C": np.round(temp_c, 1),
        "Humidity_Pct": np.round(humidity_pct, 1),
        "SolarGen_MW": np.round(solar_mw, 1),
        "Load_MW": np.round(load_mw, 1)
    })
