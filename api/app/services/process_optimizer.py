"""
Phase 2 Process Optimizer for OreCortex — Bacadéhuachi, Sonora.

Uses 4 GradientBoostingRegressor models to predict optimal Na₂SO₄ roasting parameters
from the full XRF sensor output — including Al, Si, Fe (display-only in Phase 1).

Process route: Na₂SO₄ sulfation roasting at 950 °C → water leaching → Li₂CO₃ precipitation.

Key metallurgical relationships:
  Ca (calcite) competes with Li in the kiln → consumes Na₂SO₄ → drives higher dose
  Si (silica, quartz) → ore hardness → affects beneficiation grind time
  K is a CO-PRODUCT (K₂SO₄) — positive credit, not a penalty
  High moisture → kiln pre-drying load → slight efficiency hit

Phase 1 = GradientBoostingClassifier  (binary: PROCESS / REJECT)
Phase 2 = GradientBoostingRegressor × 4 targets (continuous regression)

Features (9): [li_pct, k_pct, ca_pct, k_li_ratio, al_pct, si_pct, fe_pct, clay_enc, moisture_pct]
Targets (4):  na2so4_dose_ratio, bene_mill_time_h, roast_temp_celsius, expected_recovery_pct
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

import numpy as np
from sklearn.ensemble import GradientBoostingRegressor

if TYPE_CHECKING:
    from app.models.ore import OptimizerRecommendation, SensorReading

logger = logging.getLogger("orecortex.optimizer")

# ─────────────────────────────────────────────────────────────────────────────
# Constants (Sonora Na₂SO₄ route)
# ─────────────────────────────────────────────────────────────────────────────

_LI2CO3_PRICE_USD_PER_T: float = 20_000.0
_LCE_FACTOR: float = 5.323
_K2SO4_PRICE_USD_PER_T: float = 280.0
_K2SO4_CONVERSION: float = 2.231      # kg K₂SO₄ per kg K
_NA2SO4_REAGENT_COST_USD_PER_KG: float = 0.10   # ~$100/t Na₂SO₄

# Base processing parameters by clay type (POLY/HEC/MIXED)
_BASE_NA2SO4_RATIO: dict[str, float]  = {"POLY": 0.30, "HEC": 0.35, "MIXED": 0.32}
_BASE_ROAST_TEMP:   dict[str, float]  = {"POLY": 950.0, "HEC": 955.0, "MIXED": 952.0}
_BASE_RECOVERY_PCT: dict[str, float]  = {"POLY": 72.0, "HEC": 69.8, "MIXED": 70.5}

# Clay type → integer encoding for ML feature
_CLAY_ENC: dict[str, int] = {"POLY": 0, "HEC": 1, "MIXED": 2}

# Threshold for recommending optimisation
_PROFIT_IMPROVEMENT_THRESHOLD_USD: float = 20.0

# Ca penalty threshold to name a driver
_CA_DRIVER_THRESHOLD_USD_PER_T: float = 5.0

# Si threshold to name SILICA_HARDNESS driver
_SI_HARDNESS_THRESHOLD_PCT: float = 32.0

# Moisture threshold to name HIGH_MOISTURE driver
_MOISTURE_THRESHOLD_PCT: float = 18.0


# ─────────────────────────────────────────────────────────────────────────────
# Main class
# ─────────────────────────────────────────────────────────────────────────────

class ProcessOptimizer:
    """
    Regression ML model for process parameter optimisation — Na₂SO₄ roasting route.

    Trained at startup on 10 k synthetic metallurgical samples.
    `recommend()` is advisory — it never changes the Phase 1 PROCESS/REJECT decision.
    """

    def __init__(self) -> None:
        self._models:   dict[str, GradientBoostingRegressor] = {}
        self._model_r2: dict[str, float] = {}
        self._trained:  bool = False

    # ------------------------------------------------------------------
    # Training
    # ------------------------------------------------------------------

    def train(self, n_samples: int = 10_000, random_state: int = 42) -> None:
        """
        Generate synthetic Na₂SO₄ roasting training data and fit 4 regression models.

        Training label relationships (deterministic rules + Gaussian noise):
          • Na₂SO₄ dose : base + Ca penalty (0.02 ratio/% Ca above 2%) + moisture bump
          • Bene time   : base + Si hardness (0.05 h/% Si above 28%) + Al hardness (0.03 h/%)
          • Roast temp  : base + Ca penalty (3 °C/% Ca above 2.5%)
          • Recovery    : base − Ca penalty − Si penalty − moisture penalty + reagent bonus + temp bonus
        """
        rng = np.random.default_rng(random_state)

        # ── Feature generation ──────────────────────────────────────────────
        li_pct     = rng.uniform(0.18, 0.45, n_samples)
        k_pct      = li_pct * rng.uniform(3.5, 6.5, n_samples)   # K correlated with Li
        ca_pct     = rng.uniform(0.3,  4.0,  n_samples)
        al_pct     = rng.uniform(5.0,  18.0, n_samples)
        si_pct     = rng.uniform(18.0, 40.0, n_samples)
        fe_pct     = rng.uniform(0.5,  5.0,  n_samples)
        moisture   = rng.uniform(4.0,  22.0, n_samples)
        clay_types = rng.choice(["POLY", "HEC", "MIXED"],
                                p=[0.35, 0.45, 0.20], size=n_samples)

        clay_enc  = np.array([_CLAY_ENC[c] for c in clay_types], dtype=float)
        k_li_ratio = k_pct / np.maximum(li_pct, 0.001)

        # ── Target: Na₂SO₄ dose ratio ────────────────────────────────────────
        base_dose   = np.array([_BASE_NA2SO4_RATIO[c] for c in clay_types])
        ca_dose_pen = np.maximum(0.0, ca_pct - 2.0) * 0.02   # extra Na₂SO₄ for calcite
        mst_dose    = np.maximum(0.0, moisture - 15.0) * 0.005
        na2so4_dose = np.clip(base_dose + ca_dose_pen + mst_dose, 0.25, 0.45)
        na2so4_dose += rng.normal(0, 0.005, n_samples)
        na2so4_dose  = np.clip(na2so4_dose, 0.25, 0.45)

        # ── Target: Beneficiation mill time (h) ──────────────────────────────
        bene_time      = 2.0 + np.maximum(0.0, si_pct - 28.0) * 0.05
        bene_time     += np.maximum(0.0, al_pct - 10.0) * 0.03
        bene_time      = np.clip(bene_time, 1.5, 4.0)
        bene_time     += rng.normal(0, 0.05, n_samples)
        bene_time      = np.clip(bene_time, 1.5, 4.0)

        # ── Target: Roast temperature (°C) ───────────────────────────────────
        base_temp   = np.array([_BASE_ROAST_TEMP[c] for c in clay_types])
        ca_temp_pen = np.maximum(0.0, ca_pct - 2.5) * 3.0   # higher Ca → higher temp
        roast_temp  = np.clip(base_temp + ca_temp_pen, 920.0, 980.0)
        roast_temp += rng.normal(0, 1.0, n_samples)
        roast_temp  = np.clip(roast_temp, 920.0, 980.0)

        # ── Target: Expected overall recovery (%) with optimal params ─────────
        base_rec_pct   = np.array([_BASE_RECOVERY_PCT[c] for c in clay_types])
        ca_rec_pen     = np.maximum(0.0, ca_pct - 2.5) * 0.8   # % per % Ca above 2.5
        si_rec_pen     = np.maximum(0.0, si_pct - 32.0) * 0.3   # poor liberation at high Si
        mst_rec_pen    = np.maximum(0.0, moisture - 18.0) * 0.4  # drying efficiency loss

        # Reagent bonus: correct Na₂SO₄ dose improves recovery
        extra_dose_ratio = np.maximum(0.0, na2so4_dose - base_dose)
        reagent_bonus    = np.minimum(3.0, extra_dose_ratio * 40.0)

        # Temp bonus: slightly above-base temp improves kinetics
        temp_bonus = np.maximum(0.0, roast_temp - base_temp) * 0.15

        optimal_recovery = (
            base_rec_pct
            - ca_rec_pen
            - si_rec_pen
            - mst_rec_pen
            + reagent_bonus
            + temp_bonus
        )
        optimal_recovery += rng.normal(0, 1.0, n_samples)
        optimal_recovery  = np.clip(optimal_recovery, 40.0, 85.0)

        # ── Feature matrix ──────────────────────────────────────────────────
        X = np.column_stack([
            li_pct, k_pct, ca_pct, k_li_ratio,
            al_pct, si_pct, fe_pct, clay_enc, moisture,
        ])

        targets: dict[str, np.ndarray] = {
            "na2so4_dose": na2so4_dose,
            "bene_time":   bene_time,
            "roast_temp":  roast_temp,
            "recovery":    optimal_recovery,
        }

        # ── Train/test split ────────────────────────────────────────────────
        n         = len(X)
        perm      = rng.permutation(n)
        split_at  = int(0.9 * n)
        tr_idx, te_idx = perm[:split_at], perm[split_at:]
        X_tr, X_te = X[tr_idx], X[te_idx]

        # ── Fit one GradientBoostingRegressor per target ─────────────────
        for name, y in targets.items():
            y_tr, y_te = y[tr_idx], y[te_idx]
            model = GradientBoostingRegressor(
                n_estimators=300,
                max_depth=5,
                learning_rate=0.05,
                subsample=0.8,
                random_state=random_state,
                n_iter_no_change=15,
                validation_fraction=0.1,
                tol=1e-4,
            )
            model.fit(X_tr, y_tr)
            r2 = model.score(X_te, y_te)
            self._models[name]   = model
            self._model_r2[name] = r2
            logger.info("  ProcessOptimizer target=%s R²=%.4f", name, r2)

        self._trained = True
        avg_r2 = sum(self._model_r2.values()) / len(self._model_r2)
        logger.info(
            "ProcessOptimizer trained | samples=%d | avg_R²=%.4f | targets=%s",
            n_samples,
            avg_r2,
            list(self._model_r2.keys()),
        )

    # ------------------------------------------------------------------
    # Inference
    # ------------------------------------------------------------------

    def recommend(
        self,
        sensor_reading: "SensorReading",
        process_cost_usd: float,
        expected_revenue_usd: float,
        expected_profit_usd: float,
    ) -> "OptimizerRecommendation":
        """
        Generate an ML-driven optimisation recommendation for a PROCESS batch.

        Called only when Phase 1 decision == PROCESS and a sensor reading is available.
        The recommendation is purely advisory — Phase 1 decision is never changed.
        """
        if not self._trained:
            raise RuntimeError("ProcessOptimizer must be trained before calling recommend()")

        from app.models.ore import OreComposition, OptimizerRecommendation

        sr       = sensor_reading
        clay_key = sr.clay_type.value

        # ── Feature vector ──────────────────────────────────────────────────
        k_li_ratio = sr.k_pct / max(sr.li_pct, 0.001)
        clay_enc   = float(_CLAY_ENC.get(clay_key, 1))
        X = np.array([[
            sr.li_pct, sr.k_pct, sr.ca_pct, k_li_ratio,
            sr.al_pct, sr.si_pct, sr.fe_pct, clay_enc, sr.moisture_pct,
        ]])

        # ── ML predictions ──────────────────────────────────────────────────
        ml_na2so4_ratio = float(np.clip(self._models["na2so4_dose"].predict(X)[0], 0.25, 0.45))
        ml_bene_time    = float(np.clip(self._models["bene_time"].predict(X)[0], 1.5, 4.0))
        ml_roast_temp   = float(np.clip(self._models["roast_temp"].predict(X)[0], 920.0, 980.0))
        ml_recovery     = float(np.clip(self._models["recovery"].predict(X)[0], 40.0, 85.0))

        # ── Baseline recovery (Phase 1 rule-based) ──────────────────────────
        from app.services.economics import calculate_recovery
        comp = OreComposition(
            li_pct=sr.li_pct,
            k_pct=sr.k_pct,
            ca_pct=sr.ca_pct,
            moisture_pct=sr.moisture_pct,
            clay_type=sr.clay_type,
        )
        baseline_recovery_pct = round(calculate_recovery(comp) * 100.0, 2)
        recovery_delta_pct    = round(ml_recovery - baseline_recovery_pct, 2)

        # ── Calcite penalty on Na₂SO₄ consumption (analytical) ──────────────
        ca_extra_ratio   = max(0.0, sr.ca_pct - 2.5) * 0.02   # extra ratio units needed
        acid_usd_per_t   = ca_extra_ratio * 1000.0 * _NA2SO4_REAGENT_COST_USD_PER_KG
        acid_penalty_total = round(acid_usd_per_t * sr.weight_tons, 2)

        # ── Updated economics using ML-optimised recovery ────────────────────
        li_kg        = (sr.li_pct / 100.0) * sr.weight_tons * 1_000.0
        lce_kg       = li_kg * (ml_recovery / 100.0) * _LCE_FACTOR
        updated_li_rev = (lce_kg / 1_000.0) * _LI2CO3_PRICE_USD_PER_T
        k_kg         = (sr.k_pct / 100.0) * sr.weight_tons * 1_000.0
        k2so4_kg     = k_kg * _K2SO4_CONVERSION
        k_credit     = (k2so4_kg / 1_000.0) * _K2SO4_PRICE_USD_PER_T
        updated_revenue = round(updated_li_rev + k_credit, 2)
        updated_cost    = round(process_cost_usd + acid_penalty_total, 2)
        updated_profit  = round(updated_revenue - updated_cost, 2)

        profit_improvement = round(updated_profit - expected_profit_usd, 2)
        is_optimizable     = profit_improvement >= _PROFIT_IMPROVEMENT_THRESHOLD_USD

        # ── Primary driver ───────────────────────────────────────────────────
        primary_driver = _determine_driver(sr, acid_usd_per_t)

        # ── Model confidence (average R² proxy) ─────────────────────────────
        model_confidence = round(
            sum(self._model_r2.values()) / len(self._model_r2), 3
        )

        # ── Recommendation text ──────────────────────────────────────────────
        recommendation_text = _build_recommendation_text(
            sr=sr,
            ml_recovery=ml_recovery,
            baseline_recovery=baseline_recovery_pct,
            delta=recovery_delta_pct,
            acid_penalty_total=acid_penalty_total,
            ml_na2so4=ml_na2so4_ratio,
            ml_bene_time=ml_bene_time,
            ml_roast_temp=ml_roast_temp,
            profit_improvement=profit_improvement,
            is_optimizable=is_optimizable,
            driver=primary_driver,
        )

        # Map to OptimizerRecommendation fields:
        # reagent_kg_per_t → Na₂SO₄ dose in kg/t (ratio × 1000)
        # mill_time_hours  → beneficiation mill time (h)
        # leach_temp_celsius → roast temperature (°C)
        return OptimizerRecommendation(
            reagent_kg_per_t=round(ml_na2so4_ratio * 1000.0, 1),
            mill_time_hours=round(ml_bene_time, 2),
            leach_temp_celsius=round(ml_roast_temp, 1),
            predicted_recovery_pct=round(ml_recovery, 2),
            baseline_recovery_pct=baseline_recovery_pct,
            recovery_delta_pct=recovery_delta_pct,
            acid_penalty_usd_per_t=round(acid_usd_per_t, 2),
            acid_penalty_total_usd=acid_penalty_total,
            updated_process_cost_usd=updated_cost,
            updated_revenue_usd=updated_revenue,
            updated_profit_usd=updated_profit,
            is_optimizable=is_optimizable,
            profit_improvement_usd=round(profit_improvement, 2) if is_optimizable else 0.0,
            primary_driver=primary_driver,
            recommendation_text=recommendation_text,
            model_confidence=model_confidence,
        )


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

def _determine_driver(
    sr: "SensorReading",
    acid_usd_per_t: float,
) -> str:
    """Identify the dominant metallurgical cost driver for this batch."""
    if acid_usd_per_t >= _CA_DRIVER_THRESHOLD_USD_PER_T:
        return "HIGH_CALCIUM"
    if sr.si_pct > _SI_HARDNESS_THRESHOLD_PCT:
        return "SILICA_HARDNESS"
    if sr.moisture_pct > _MOISTURE_THRESHOLD_PCT:
        return "HIGH_MOISTURE"
    return "OPTIMAL"


def _build_recommendation_text(
    sr: "SensorReading",
    ml_recovery: float,
    baseline_recovery: float,
    delta: float,
    acid_penalty_total: float,
    ml_na2so4: float,
    ml_bene_time: float,
    ml_roast_temp: float,
    profit_improvement: float,
    is_optimizable: bool,
    driver: str,
) -> str:
    """Generate a human-readable operator summary for the optimizer recommendation."""
    sign = "+" if delta >= 0 else ""

    if is_optimizable:
        if driver == "HIGH_CALCIUM":
            return (
                f"High Ca ({sr.ca_pct:.1f}%) detected — calcite consumes Na₂SO₄. "
                f"Increase dose to {ml_na2so4 * 1000:.0f} kg/t at {ml_roast_temp:.0f}°C. "
                f"Recovery: {baseline_recovery:.1f}% → {ml_recovery:.1f}% ({sign}{delta:.1f}%). "
                f"Net gain +${profit_improvement:.0f}."
            )
        if driver == "SILICA_HARDNESS":
            return (
                f"Siliceous ore (Si={sr.si_pct:.1f}%) — extend bene mill time to {ml_bene_time:.1f}h "
                f"for better mineral liberation. "
                f"Recovery: {baseline_recovery:.1f}% → {ml_recovery:.1f}% ({sign}{delta:.1f}%). "
                f"Net gain +${profit_improvement:.0f}."
            )
        if driver == "HIGH_MOISTURE":
            return (
                f"High moisture ({sr.moisture_pct:.1f}%) — pre-dry before kiln feed. "
                f"Optimal roast at {ml_roast_temp:.0f}°C, dose {ml_na2so4 * 1000:.0f} kg/t. "
                f"Recovery: {baseline_recovery:.1f}% → {ml_recovery:.1f}% ({sign}{delta:.1f}%). "
                f"Net gain +${profit_improvement:.0f}."
            )
        return (
            f"ML optimizer identifies {sign}{delta:.1f}% recovery improvement. "
            f"Optimal: {ml_roast_temp:.0f}°C kiln, {ml_na2so4 * 1000:.0f} kg/t Na₂SO₄, "
            f"{ml_bene_time:.1f}h bene. Net gain +${profit_improvement:.0f}."
        )

    if driver == "HIGH_CALCIUM":
        return (
            f"Ca calcite penalty (${acid_penalty_total:.0f}) offsets recovery gain. "
            f"Apply {ml_na2so4 * 1000:.0f} kg/t Na₂SO₄ to maintain sulfation despite Ca={sr.ca_pct:.1f}%."
        )
    if driver == "SILICA_HARDNESS":
        return (
            f"Si={sr.si_pct:.1f}% — use {ml_bene_time:.1f}h bene time for optimal liberation. "
            f"Current parameters are near-optimal for this siliceous batch."
        )
    if driver == "HIGH_MOISTURE":
        return (
            f"Moisture={sr.moisture_pct:.1f}% — ensure pre-drying before kiln entry. "
            f"Current kiln parameters are appropriate for this moisture level."
        )
    return (
        f"Parameters are already optimal for this batch composition. "
        f"Rule-based params closely match ML recommendations (Δ={sign}{delta:.1f}% recovery)."
    )


# ─────────────────────────────────────────────────────────────────────────────
# Module-level singleton — trained at startup via FastAPI lifespan hook
# ─────────────────────────────────────────────────────────────────────────────

process_optimizer = ProcessOptimizer()
