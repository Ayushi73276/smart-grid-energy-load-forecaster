import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from data.grid_generator import generate_grid_telemetry
from src.load_forecaster import EnergyLoadForecaster
from src.grid_optimizer import evaluate_grid_stability


def test_smart_grid_pipeline():
    df = generate_grid_telemetry(days=30, seed=42)
    model = EnergyLoadForecaster(n_estimators=50)
    model.train(df)

    assert model.r2_pct > 75.0

    pred_mw = model.predict_single_hour(hour=19, day_of_week=2, temp_c=40.0, humidity_pct=45.0, solar_mw=0.0)
    status = evaluate_grid_stability(predicted_load_mw=pred_mw, solar_mw=0.0, grid_capacity_mw=1500.0)

    assert status["predicted_load_mw"] > 400.0
    assert status["est_co2_tons_hr"] > 0.0
    