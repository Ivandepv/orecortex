"""
AI Decision Engine for OreCortex — Bacadéhuachi, Sonora.

Two-layer decision pipeline:

  Layer 1 — ML Model (GradientBoostingClassifier)
    Trained on 10 k synthetic batches labeled by the economics model.
    Runs on calibrated XRF sensor readings.
    Produces a PROCESS/REJECT prediction + confidence score.

  Layer 2 — Economics Model
    Calculates exact cost / revenue (Li₂CO₃ + K₂SO₄) / profit for this batch.
    Always runs as a validation and fallback.

Final decision rule (confidence threshold):
  AI confidence >= 90%  → AI decision is final ("AI" or "AI_OVERRIDE")
  AI confidence <  90%  → economics decision wins ("ECONOMICS")

If no sensor reading is present (REST API calls without sensor data),
the economics model is always used.
"""

from __future__ import annotations

import math
from typing import Optional

from app.models.ore import (
    AIPrediction,
    BatchDecision,
    DecisionAction,
    OreComposition,
    OptimizedParams,
    OptimizerRecommendation,
    SensorReading,
)
from app.services.economics import (
    calculate_process_cost,
    calculate_recovery,
    calculate_revenue,
    optimise_parameters,
)

# Below this Li grade, economics rejection is near-certain — skip the ML step.
# Matches the Bacadéhuachi reserve cutoff lower bound of 1,200 ppm (0.12% Li).
_FAST_REJECT_LI_PCT = 0.12


def analyse_batch(
    composition: OreComposition,
    weight_tons: float,
    sensor_reading: Optional[SensorReading] = None,
) -> BatchDecision:
    """
    Core decision function: combines ML model + economics model.

    Parameters
    ----------
    composition:
        Ore composition used for economics (calibrated values from sensor,
        or true composition when called from REST endpoints without a sensor reading).
    weight_tons:
        Batch weight used for economics.
    sensor_reading:
        Full XRF reading passed to the ML model. When None, only economics is used.
    """
    # -----------------------------------------------------------------------
    # Fast reject (very low Li — skip ML, economics will certainly reject)
    # -----------------------------------------------------------------------
    if composition.li_pct < _FAST_REJECT_LI_PCT:
        base_cost = _estimate_base_cost(weight_tons)
        return BatchDecision(
            action=DecisionAction.REJECT,
            confidence=0.99,
            process_cost_usd=base_cost,
            expected_revenue_usd=0.0,
            expected_profit_usd=-base_cost,
            reasoning=(
                f"Li content {composition.li_pct:.3f}% is well below the Bacadéhuachi "
                f"reserve cutoff (~0.12%). Na₂SO₄ roasting would guarantee a loss."
            ),
            optimized_params=None,
            ai_prediction=None,
            decision_source="ECONOMICS",
        )

    # -----------------------------------------------------------------------
    # Economics model (always runs)
    # -----------------------------------------------------------------------
    recovery                   = calculate_recovery(composition)
    params: OptimizedParams    = optimise_parameters(composition, recovery)
    process_cost, _, _         = calculate_process_cost(weight_tons)
    expected_revenue           = calculate_revenue(composition, weight_tons, recovery)
    expected_profit            = round(expected_revenue - process_cost, 2)

    econ_action = DecisionAction.PROCESS if expected_profit > 0 else DecisionAction.REJECT

    # -----------------------------------------------------------------------
    # ML model (runs when sensor reading is available)
    # -----------------------------------------------------------------------
    ai_pred: Optional[AIPrediction] = None
    final_action   = econ_action
    decision_source = "ECONOMICS"

    if sensor_reading is not None:
        from app.services.ai_engine import AI_CONFIDENCE_THRESHOLD, ai_engine
        ai_pred = ai_engine.predict(sensor_reading)

        if ai_pred.confidence >= AI_CONFIDENCE_THRESHOLD:
            if ai_pred.action != econ_action:
                decision_source = "AI_OVERRIDE"   # AI and economics disagreed; AI won
            else:
                decision_source = "AI"             # both agree; AI confirmed it
            final_action = ai_pred.action
        else:
            decision_source = "ECONOMICS"
            final_action    = econ_action

    # -----------------------------------------------------------------------
    # Phase 2: Process Optimizer (advisory — PROCESS batches only)
    # -----------------------------------------------------------------------
    optimizer_rec: Optional[OptimizerRecommendation] = None
    if final_action == DecisionAction.PROCESS and sensor_reading is not None:
        from app.services.process_optimizer import process_optimizer
        optimizer_rec = process_optimizer.recommend(
            sensor_reading=sensor_reading,
            process_cost_usd=process_cost,
            expected_revenue_usd=expected_revenue,
            expected_profit_usd=expected_profit,
        )

    # -----------------------------------------------------------------------
    # Confidence for the final decision
    # -----------------------------------------------------------------------
    if ai_pred is not None and decision_source != "ECONOMICS":
        confidence = ai_pred.confidence
    else:
        margin_ratio = abs(expected_profit) / max(process_cost, 1.0)
        confidence   = round(min(0.99, 0.70 + margin_ratio * 0.5), 3)

    # -----------------------------------------------------------------------
    # Reasoning
    # -----------------------------------------------------------------------
    reasoning = _build_reasoning(
        composition, weight_tons, recovery,
        process_cost, expected_revenue, expected_profit,
        final_action, ai_pred, decision_source,
        params,
    )

    # Append optimizer insight when Ca penalty is significant
    if optimizer_rec is not None and optimizer_rec.acid_penalty_total_usd >= 50.0:
        reasoning += (
            f" ⚠ Calcite penalty ${optimizer_rec.acid_penalty_total_usd:.0f} "
            f"({optimizer_rec.primary_driver}) — apply "
            f"{optimizer_rec.reagent_kg_per_t:.0f} kg/t Na₂SO₄."
        )

    return BatchDecision(
        action=final_action,
        confidence=confidence,
        process_cost_usd=process_cost,
        expected_revenue_usd=expected_revenue,
        expected_profit_usd=expected_profit,
        reasoning=reasoning,
        optimized_params=params if final_action == DecisionAction.PROCESS else None,
        ai_prediction=ai_pred,
        decision_source=decision_source,
        optimizer_recommendation=optimizer_rec,
    )


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _estimate_base_cost(weight_tons: float) -> float:
    """Quick cost proxy for the fast-reject path."""
    from app.config import settings
    return round(
        (settings.processing_cost_usd_per_ton + settings.mining_cost_usd_per_ton)
        * weight_tons,
        2,
    )


def _build_reasoning(
    composition: OreComposition,
    weight_tons: float,
    recovery: float,
    cost: float,
    revenue: float,
    profit: float,
    action: DecisionAction,
    ai_pred: Optional[AIPrediction],
    decision_source: str,
    params: OptimizedParams,
) -> str:
    from app.config import settings
    li_kg   = (composition.li_pct / 100.0) * weight_tons * 1_000.0 * recovery
    lce_kg  = li_kg * settings.lce_factor
    k_li    = composition.k_pct / max(composition.li_pct, 0.001)
    source_tag = f"[{decision_source}]"

    if action == DecisionAction.PROCESS:
        base = (
            f"{source_tag} Li {composition.li_pct:.3f}% · {recovery * 100:.1f}% recovery "
            f"→ {li_kg:.1f} kg Li → {lce_kg:.1f} kg Li₂CO₃ (${revenue:,.0f} revenue incl. K₂SO₄). "
            f"Cost ${cost:,.0f} → profit ${profit:+,.0f}. "
            f"Roast {params.roast_temp_celsius:.0f}°C · Na₂SO₄ ratio {params.na2so4_ratio:.2f} · "
            f"K {composition.k_pct:.2f}% → K₂SO₄ credit ${params.k2so4_credit_usd * weight_tons:.0f}."
        )
    else:
        base = (
            f"{source_tag} Li {composition.li_pct:.3f}% · {recovery * 100:.1f}% recovery "
            f"→ only {li_kg:.1f} kg Li → {lce_kg:.1f} kg Li₂CO₃ (${revenue:,.0f} revenue). "
            f"Cost ${cost:,.0f} → loss ${profit:+,.0f}. Diverting to tailings. "
            f"Clay {composition.clay_type.value} · K/Li {k_li:.1f}."
        )

    if ai_pred is not None and decision_source == "AI_OVERRIDE":
        econ_verdict = "PROCESS" if profit > 0 else "REJECT"
        base += (
            f" ⚠ AI overrode economics (AI={ai_pred.action.value} "
            f"conf={ai_pred.confidence * 100:.0f}% vs econ={econ_verdict})."
        )

    return base
