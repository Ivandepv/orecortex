"""
AI Decision Engine — OreCortex (Bacadéhuachi, Sonora route).

Trains a scikit-learn GradientBoostingClassifier on synthetic data generated
from the economics model, then uses it to make fast (< 1 ms) PROCESS / REJECT
decisions on calibrated XRF sensor readings.

Training label: 1 = PROCESS (economics profit > 0), 0 = REJECT.

Features used (Na₂SO₄ roasting route):
  li_pct        — calibrated Li grade (primary driver)
  k_pct         — K grade (positive signal: K₂SO₄ credit)
  ca_pct        — Ca grade (negative: calcite penalises kiln)
  k_li_ratio    — K/Li ratio: high K improves credit margin
  ca_li_ratio   — Ca/Li ratio: high Ca/Li → poor economics
  weight_tons   — batch size (larger → higher absolute cost threshold)
  clay_enc      — clay type encoded (POLY=0, HEC=1, MIXED=2)
  moisture_pct  — moisture affects kiln efficiency

Confidence threshold (AI_CONFIDENCE_THRESHOLD):
  If model confidence >= 0.90  → AI decision overrides economics.
  If model confidence <  0.90  → economics model makes the final call.

The model is trained once at API startup (~0.5 s on 10 k samples).
"""

from __future__ import annotations

import logging
import random

import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler

from app.models.ore import AIPrediction, ClayType, DecisionAction, OreComposition, SensorReading

logger = logging.getLogger(__name__)

# Confidence required for the AI to override the economics model
AI_CONFIDENCE_THRESHOLD = 0.90

# Clay type → integer encoding
_CLAY_ENC: dict[ClayType, int] = {
    ClayType.POLY:  0,
    ClayType.HEC:   1,
    ClayType.MIXED: 2,
}

_FEATURE_NAMES = [
    "li_pct",
    "k_pct",
    "ca_pct",
    "k_li_ratio",
    "ca_li_ratio",
    "weight_tons",
    "clay_enc",
    "moisture_pct",
]

# Deposit composition distributions (Bacadéhuachi, Sonora — two clay zones)
_CLAY_WEIGHTS = [0.35, 0.45, 0.20]   # POLY, HEC, MIXED
_LI_RANGE: dict[ClayType, tuple[float, float]] = {
    ClayType.POLY:  (0.25, 0.43),   # Lower Clay — higher grade
    ClayType.HEC:   (0.19, 0.28),   # Upper Clay — lower grade, ~40% below breakeven
    ClayType.MIXED: (0.22, 0.38),   # Transitional
}
_K_LI_RATIO_RANGE = (3.5, 6.5)     # K/Li ratio range (K correlated with Li in mica)
_CA_RANGE          = (0.5, 3.5)     # wt% Ca (calcite impurity)


def _features_from_reading(reading: SensorReading) -> np.ndarray:
    """Extract and compute the 8 model features from a calibrated sensor reading."""
    k_li  = reading.k_pct  / max(reading.li_pct, 0.001)
    ca_li = reading.ca_pct / max(reading.li_pct, 0.001)
    return np.array([[
        reading.li_pct,
        reading.k_pct,
        reading.ca_pct,
        k_li,
        ca_li,
        reading.weight_tons,
        float(_CLAY_ENC[reading.clay_type]),
        reading.moisture_pct,
    ]])


class AIEngine:
    """
    Singleton ML decision engine.

    Call train() once at startup, then predict() for every incoming batch.
    """

    def __init__(self) -> None:
        self.model = GradientBoostingClassifier(
            n_estimators=300,
            learning_rate=0.05,
            max_depth=4,
            subsample=0.8,
            min_samples_leaf=10,
            random_state=42,
        )
        self.scaler  = StandardScaler()
        self._trained = False

    # ------------------------------------------------------------------
    # Training
    # ------------------------------------------------------------------

    def train(self, n_samples: int = 10_000) -> None:
        """
        Generate synthetic training data from the economics model and fit the classifier.

        The economics model is the "ground truth" label source — any batch where
        profit > 0 is labelled PROCESS (1), otherwise REJECT (0).
        Noise is NOT added to training features (the model learns the clean
        decision boundary; noisy sensor data provides natural uncertainty at
        inference time).
        """
        from app.services.economics import (
            calculate_process_cost,
            calculate_recovery,
            calculate_revenue,
            optimise_parameters,
        )

        clay_types = list(ClayType)
        X: list[list[float]] = []
        y: list[int] = []

        for _ in range(n_samples):
            clay = random.choices(clay_types, weights=_CLAY_WEIGHTS, k=1)[0]
            li_min, li_max = _LI_RANGE[clay]
            # betavariate(2, 2.5) → slight negative skew → realistic mix of PROCESS/REJECT
            li  = random.betavariate(2, 2.5) * (li_max - li_min) + li_min
            # K correlated with Li (both in clay mineral)
            k_li_ratio = random.uniform(*_K_LI_RATIO_RANGE)
            k   = li * k_li_ratio
            ca  = random.uniform(*_CA_RANGE)
            mst = random.uniform(4.0, 20.0)
            wt  = random.uniform(22.0, 42.0)

            comp     = OreComposition(li_pct=li, k_pct=k, ca_pct=ca,
                                      moisture_pct=mst, clay_type=clay)
            recovery = calculate_recovery(comp)
            params   = optimise_parameters(comp, recovery)
            cost, _, _ = calculate_process_cost(wt)
            revenue  = calculate_revenue(comp, wt, recovery)
            profit   = revenue - cost

            k_li  = k  / max(li, 0.001)
            ca_li = ca / max(li, 0.001)
            X.append([li, k, ca, k_li, ca_li, wt, float(_CLAY_ENC[clay]), mst])
            y.append(1 if profit > 0 else 0)

        X_arr = np.array(X, dtype=np.float64)
        y_arr = np.array(y, dtype=np.int32)

        X_scaled = self.scaler.fit_transform(X_arr)
        self.model.fit(X_scaled, y_arr)
        self._trained = True

        train_acc    = self.model.score(X_scaled, y_arr)
        process_frac = y_arr.mean()
        logger.info(
            "AIEngine trained | samples=%d | train_acc=%.1f%% | process_rate=%.1f%%",
            n_samples,
            train_acc * 100,
            process_frac * 100,
        )

    # ------------------------------------------------------------------
    # Inference
    # ------------------------------------------------------------------

    def predict(self, reading: SensorReading) -> AIPrediction:
        """
        Run inference on a calibrated XRF sensor reading.

        Returns AIPrediction with:
          action      — PROCESS or REJECT
          confidence  — max class probability (0.5–1.0)
          top_features — sorted feature importances from the trained model
        """
        if not self._trained:
            raise RuntimeError("AIEngine.predict() called before train().")

        features        = _features_from_reading(reading)
        features_scaled = self.scaler.transform(features)

        proba = self.model.predict_proba(features_scaled)[0]
        # class 0 = REJECT, class 1 = PROCESS (sklearn sorts classes ascending)
        process_prob = float(proba[1])

        action     = DecisionAction.PROCESS if process_prob >= 0.5 else DecisionAction.REJECT
        confidence = float(max(proba))

        # Build feature importance dict (model-global, not per-sample SHAP)
        importances = {
            name: round(float(imp), 4)
            for name, imp in zip(_FEATURE_NAMES, self.model.feature_importances_)
        }
        top_features = dict(
            sorted(importances.items(), key=lambda x: x[1], reverse=True)
        )

        return AIPrediction(
            action=action,
            confidence=round(confidence, 4),
            top_features=top_features,
        )


# ---------------------------------------------------------------------------
# Module-level singleton — trained by main.py lifespan hook
# ---------------------------------------------------------------------------

ai_engine = AIEngine()
