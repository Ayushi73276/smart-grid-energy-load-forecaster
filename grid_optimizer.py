def evaluate_grid_stability(predicted_load_mw: float, solar_mw: float, grid_capacity_mw: float = 1500.0) -> dict:
    """Computes grid reserve margin, utilization %, net thermal load, and overload alerts."""
    net_thermal_mw = max(0.0, round(predicted_load_mw - solar_mw, 1))
    utilization_pct = round((predicted_load_mw / max(grid_capacity_mw, 1.0)) * 100, 1)
    reserve_margin_mw = round(grid_capacity_mw - predicted_load_mw, 1)
    est_co2_tons_hr = round(net_thermal_mw * 0.72, 1)  # ~0.72 tCO2/MWh coal-gas blended factor

    if utilization_pct >= 90.0:
        status = "🚨 CRITICAL PEAK OVERLOAD RISK"
        action = "Activate battery storage discharge, trigger demand-response tariffs & bring peaker units online."
    elif utilization_pct >= 75.0:
        status = "⚠️ HIGH LOAD WARNING"
        action = "Pre-warm spinning reserves and shift flexible EV/industrial charging loads off-peak."
    else:
        status = "✅ STABLE GRID OPERATION"
        action = "Maintain optimal renewable dispatch and charge grid-scale battery reserves."

    return {
        "predicted_load_mw": predicted_load_mw,
        "net_thermal_mw": net_thermal_mw,
        "utilization_pct": utilization_pct,
        "reserve_margin_mw": reserve_margin_mw,
        "est_co2_tons_hr": est_co2_tons_hr,
        "status": status,
        "action": action
    }
