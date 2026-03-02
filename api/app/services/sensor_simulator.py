"""
XRF Sensor Simulator for OreCortex — Bacadéhuachi, Sonora.

Simulates the Olympus Vanta C pXRF analyzer output for incoming ore batches.
Takes the "true" ore composition (hidden ground truth) and adds realistic
instrument noise to produce a SensorReading that the AI and economics models
actually see — exactly as a real plant would work.

Elements measured:
  Li  : 4% relative error (light element — XRF has lower sensitivity below Z=20)
  K   : 1.5% relative error (heavy enough for good XRF signal)
  Ca  : 2% relative error
  Background (Al, Si, Fe): drawn from realistic clay matrix distributions

Clay type classifier (NIR spectroscopy):
  92% accuracy — 8% misclassification to a random other clay type
"""

from __future__ import annotations

import random

from app.models.ore import ClayType, OreComposition, SensorReading

# XRF relative 1-sigma errors per element
_LI_RELATIVE_ERROR  = 0.04    # 4%  — light element, poor XRF sensitivity
_K_RELATIVE_ERROR   = 0.015   # 1.5% — potassium reads well on portable XRF
_CA_RELATIVE_ERROR  = 0.02    # 2%

# Post-calibration residual error (matrix-effect correction)
_CAL_RESIDUAL_ERROR = 0.01    # 1% residual after calibration

# NIR clay classifier accuracy
_CLAY_CLASSIFIER_ACCURACY = 0.92  # 8% misclassification rate


def simulate_xrf_scan(composition: OreComposition, weight_tons: float) -> SensorReading:
    """
    Produce a realistic SensorReading from the true ore composition.

    Steps:
      1. Add Gaussian XRF noise to Li, K, Ca
      2. Apply matrix-effect calibration (reduces noise ~50%)
      3. Generate realistic background minerals (Al, Si, Fe)
      4. Simulate clay type classification with 8% error rate
      5. Add moisture sensor noise (±0.6% absolute)
      6. Add load cell noise (±0.2% relative — very accurate)
      7. Generate scan metadata
    """
    # --- 1. Raw XRF readings with Gaussian noise ---
    li_raw = _noisy(composition.li_pct, _LI_RELATIVE_ERROR)
    k_raw  = _noisy(composition.k_pct,  _K_RELATIVE_ERROR)
    ca_raw = _noisy(composition.ca_pct, _CA_RELATIVE_ERROR)

    # --- 2. Calibration pass (matrix-effect correction) ---
    # Each element gets an independent calibration factor ~1.0 ± 1%
    li_cal = round(li_raw * random.gauss(1.0, _CAL_RESIDUAL_ERROR), 4)
    k_cal  = round(k_raw  * random.gauss(1.0, _CAL_RESIDUAL_ERROR), 3)
    ca_cal = round(ca_raw * random.gauss(1.0, _CAL_RESIDUAL_ERROR), 3)

    # Clamp to physical bounds
    li_cal = max(0.001, li_cal)
    k_cal  = max(0.01,  k_cal)
    ca_cal = max(0.01,  ca_cal)

    # --- 3. Background mineral matrix (aluminosilicate clay composition) ---
    # Bacadéhuachi clay mineralogy: Al-Si-rich matrix, modest Fe from iron oxides
    al_pct = round(random.gauss(9.5, 1.5), 2)    # typical 6–14%
    si_pct = round(random.gauss(30.0, 3.5), 2)   # typical 22–40%
    fe_pct = round(random.gauss(2.5, 0.5), 2)    # typical 1.4–3.8%

    al_pct = max(5.0,  min(18.0, al_pct))
    si_pct = max(15.0, min(45.0, si_pct))
    fe_pct = max(0.5,  min(6.0,  fe_pct))

    # --- 4. Clay type classification (NIR spectroscopy) ---
    if random.random() < _CLAY_CLASSIFIER_ACCURACY:
        clay_type = composition.clay_type
    else:
        others = [ct for ct in ClayType if ct != composition.clay_type]
        clay_type = random.choice(others)

    # --- 5. Moisture sensor (infrared, ±0.6% absolute) ---
    moisture = composition.moisture_pct + random.gauss(0.0, 0.6)
    moisture = round(max(2.0, min(30.0, moisture)), 1)

    # --- 6. Load cell weight (±0.2% relative — very accurate) ---
    weight = weight_tons * random.gauss(1.0, 0.002)
    weight = round(max(1.0, weight), 1)

    # --- 7. Scan metadata ---
    scan_ms        = random.randint(2_400, 3_200)   # Vanta C: 2–4 s scan
    sensor_quality = round(random.uniform(0.93, 0.99), 3)

    return SensorReading(
        li_pct=li_cal,
        k_pct=k_cal,
        ca_pct=ca_cal,
        al_pct=al_pct,
        si_pct=si_pct,
        fe_pct=fe_pct,
        moisture_pct=moisture,
        weight_tons=weight,
        clay_type=clay_type,
        li_pct_raw=round(li_raw, 4),
        k_pct_raw=round(k_raw, 3),
        ca_pct_raw=round(ca_raw, 3),
        sensor_quality=sensor_quality,
        scan_duration_ms=scan_ms,
    )


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def _noisy(true_val: float, rel_err: float) -> float:
    """Add zero-mean Gaussian noise with the given relative 1-sigma error."""
    sigma = rel_err * abs(true_val)
    return max(0.001, true_val + random.gauss(0.0, sigma))
