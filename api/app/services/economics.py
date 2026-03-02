"""
Lithium clay processing economics model — Bacadéhuachi, Sonora (Mexico).

Process route: Na₂SO₄ sulfation roasting at 950 °C → water leaching → Li₂CO₃ precipitation.

Key parameters (from Bacadéhuachi PFS / Sonora deposit studies):
  Li₂CO₃ price     : $20,000 / t LCE  (early 2026)
  LCE factor        : 5.323  kg Li₂CO₃ per kg Li
  Processing cost   : $179 / t ore  (direct; includes kiln energy, Na₂SO₄, leaching, overhead)
  Mining cost       : $7 / t ore    (open-pit + haulage)
  K₂SO₄ credit     : $280 / t K₂SO₄ (SOP market; 2.231 kg K₂SO₄ per kg K)

Overall recovery    : 69.8%  = 85% beneficiation × 82% roast+leach extraction
  Polylithionite (POLY): 72.0% (mica liberates readily in bene circuit)
  Hectorite (HEC)      : 69.8% (smectite — standard)
  Mixed                : 70.5%

Economic breakeven  : ≈ 0.24% Li  (at mean K ~1.2%, mean batch 28 t)
Reserve cutoff      : 1,200–1,800 ppm Li (deposit reserve model)

Reference batch economics (Bacadéhuachi showcase):
  REJECT: 30t, 0.19% Li, HEC  → cost $5,580  revenue $4,405  loss  -$1,175 ✓
  GOOD  : 28t, 0.38% Li, POLY → cost $5,208  revenue $8,471  profit +$3,263 ✓
"""

from __future__ import annotations

from app.config import settings
from app.models.ore import ClayType, OreComposition, OptimizedParams


# ---------------------------------------------------------------------------
# Recovery model (Na₂SO₄ roasting route)
# ---------------------------------------------------------------------------

# Base overall recovery by clay type
# = beneficiation_recovery × roast_leach_extraction
_BASE_RECOVERY: dict[ClayType, float] = {
    ClayType.POLY:  0.720,   # Polylithionite mica: 88% bene × 82% extraction
    ClayType.HEC:   0.698,   # Hectorite smectite:  85% bene × 82% extraction
    ClayType.MIXED: 0.705,   # Transitional blend
}

# Beneficiation recovery (crushing + grinding removes gangue)
_BENE_RECOVERY: dict[ClayType, float] = {
    ClayType.POLY:  0.88,   # Mica liberates cleanly
    ClayType.HEC:   0.85,   # Smectite slightly harder to liberate
    ClayType.MIXED: 0.865,
}

# Roast + leach extraction (fixed — kiln chemistry driven)
_EXTRACTION_RECOVERY = 0.82

# Ca (calcite) slightly lowers roast efficiency
# CaCO₃ consumes Na₂SO₄ to form CaSO₄, competing with Li₂SO₄ formation
_CA_THRESHOLD      = 2.5    # wt% Ca above which penalty kicks in
_CA_PENALTY_PER_PCT = 0.008 # recovery fraction lost per 1% Ca above threshold
_CA_MAX_PENALTY    = 0.06   # cap penalty at 6%

# High moisture increases kiln energy and pre-drying requirements
_MOISTURE_THRESHOLD      = 20.0   # % above which there's a slight efficiency penalty
_MOISTURE_PENALTY_PER_PCT = 0.003


def calculate_recovery(composition: OreComposition) -> float:
    """
    Predict overall Li recovery fraction (0–1) for this ore composition.

    Polylithionite (mica) liberates better in the beneficiation circuit than
    hectorite (smectite), giving it a higher base recovery.
    High Ca (calcite) penalises the roast step by consuming Na₂SO₄.
    High moisture reduces kiln efficiency slightly.
    """
    base = _BASE_RECOVERY[composition.clay_type]

    # Calcite penalty (Ca competes in the kiln)
    if composition.ca_pct > _CA_THRESHOLD:
        excess  = composition.ca_pct - _CA_THRESHOLD
        penalty = min(excess * _CA_PENALTY_PER_PCT, _CA_MAX_PENALTY)
        base   -= penalty

    # Moisture penalty (minor)
    if composition.moisture_pct > _MOISTURE_THRESHOLD:
        excess  = composition.moisture_pct - _MOISTURE_THRESHOLD
        base   -= excess * _MOISTURE_PENALTY_PER_PCT

    return max(0.40, min(0.85, round(base, 4)))


# ---------------------------------------------------------------------------
# Cost model
# ---------------------------------------------------------------------------

def calculate_process_cost(weight_tons: float) -> tuple[float, float, float]:
    """
    Return (total_cost_usd, energy_kwh, water_m3).

    Cost components (per tonne of dry ore):
      Mining      : $7 / t  (open-pit + haulage)
      Processing  : $179 / t (beneficiation, kiln, leach, Li₂CO₃ precipitation, overhead)
      ---
      Total       : $186 / t ore

    Energy tracked separately for KPI display (natural gas equivalent kWh/t):
      Beneficiation: 45 kWh/t (crushing + grinding)
      Kiln roaster : 580 kWh/t (950 °C — dominant consumer, natural gas fired)
      Water leach  : 15 kWh/t (agitation + pumps)
      Evaporation  : 90 kWh/t (Li₂CO₃ crystallisation + evaporators)
      Total        : ~730 kWh/t ore

    Water (m³/t ore):
      Water leach  : 3.0 m³/t (primary consumer)
      Evaporation  : 0.5 m³/t
      Other        : 0.2 m³/t
      Total        : ~3.7 m³/t ore
    """
    total_cost_usd = (
        settings.processing_cost_usd_per_ton + settings.mining_cost_usd_per_ton
    ) * weight_tons

    # Tracked for KPI display (not used in PROCESS/REJECT economics)
    energy_kwh = 730.0 * weight_tons
    water_m3   = 3.7   * weight_tons

    return round(total_cost_usd, 2), round(energy_kwh, 2), round(water_m3, 2)


# ---------------------------------------------------------------------------
# Per-stage physical consumption (for simulation display and KPI tracking)
# ---------------------------------------------------------------------------
# Energy in kWh / tonne of ore (natural gas equivalent where applicable)

_STAGE_ENERGY_KWH_PER_TON: dict[str, float] = {
    "INTAKE":         0.50,    # Feed conveyor
    "XRF_SENSOR":     0.01,    # Olympus Vanta C XRF (80 W, ~8 s scan)
    "DECISION_POINT": 0.002,   # Edge compute server (GPU inference)
    "BENEFICIATION":  45.0,    # Jaw crusher + ball mill + classifiers
    "KILN_ROASTER":   580.0,   # Rotary kiln at 950 °C (natural gas fired, dominant)
    "WATER_LEACH":    15.0,    # Agitated leach tanks + pumps
    "EVAPORATION":    90.0,    # Multi-effect evaporators + crystallisers
    "LI_RECOVERY":    5.0,     # Filtration + drying + packaging
    "TAILINGS":       0.50,    # Tailings belt + slurry pump
}

# Water consumption (m³ / tonne of ore)
_STAGE_WATER_M3_PER_TON: dict[str, float] = {
    "INTAKE":         0.05,    # Dust suppression
    "XRF_SENSOR":     0.00,
    "DECISION_POINT": 0.00,
    "BENEFICIATION":  0.20,    # Wet classification / dust suppression
    "KILN_ROASTER":   0.00,    # Dry process
    "WATER_LEACH":    3.00,    # Primary water consumer
    "EVAPORATION":    0.50,    # Evaporator condensate recycle
    "LI_RECOVERY":    0.20,    # Wash water + make-up
    "TAILINGS":       0.10,    # Slurry transport to TSF
}


def calculate_stage_consumption(
    stage: str,
    weight_tons: float,
) -> tuple[float, float]:
    """Return (energy_kwh, water_m3) for one batch at a specific process stage."""
    energy_per_ton = _STAGE_ENERGY_KWH_PER_TON.get(stage, 0.0)
    water_per_ton  = _STAGE_WATER_M3_PER_TON.get(stage, 0.0)
    return round(energy_per_ton * weight_tons, 2), round(water_per_ton * weight_tons, 2)


def calculate_total_consumption(weight_tons: float) -> tuple[float, float]:
    """Return total (energy_kwh, water_m3) for a batch processed through all plant stages."""
    stages = [
        "INTAKE", "XRF_SENSOR", "DECISION_POINT",
        "BENEFICIATION", "KILN_ROASTER", "WATER_LEACH", "EVAPORATION", "LI_RECOVERY",
    ]
    total_e = sum(calculate_stage_consumption(s, weight_tons)[0] for s in stages)
    total_w = sum(calculate_stage_consumption(s, weight_tons)[1] for s in stages)
    return round(total_e, 2), round(total_w, 2)


# ---------------------------------------------------------------------------
# Revenue model
# ---------------------------------------------------------------------------

def calculate_k2so4_credit(composition: OreComposition, weight_tons: float) -> float:
    """K₂SO₄ co-product credit from potassium in the ore."""
    k_kg    = (composition.k_pct / 100.0) * weight_tons * 1_000.0
    k2so4_kg = k_kg * settings.k2so4_conversion
    credit  = (k2so4_kg / 1_000.0) * settings.k2so4_price_usd_per_t
    return round(credit, 2)


def calculate_revenue(
    composition: OreComposition,
    weight_tons: float,
    recovery: float,
) -> float:
    """
    Total revenue = Li₂CO₃ product revenue + K₂SO₄ co-product credit.

    Li₂CO₃ revenue = Li_grade × weight × 1000 kg/t × recovery × LCE_factor × Li₂CO₃_price/1000
    K₂SO₄ credit   = K_grade × weight × 1000 kg/t × K₂SO₄_conversion × K₂SO₄_price/1000
    """
    # Li₂CO₃ (LCE) revenue
    li_kg     = (composition.li_pct / 100.0) * weight_tons * 1_000.0
    lce_kg    = li_kg * recovery * settings.lce_factor
    li_revenue = (lce_kg / 1_000.0) * settings.li2co3_price_usd_per_t

    # K₂SO₄ credit
    k_credit = calculate_k2so4_credit(composition, weight_tons)

    return round(li_revenue + k_credit, 2)


# ---------------------------------------------------------------------------
# Parameter optimizer
# ---------------------------------------------------------------------------

def optimise_parameters(composition: OreComposition, recovery: float) -> OptimizedParams:
    """
    Select optimal Na₂SO₄ roasting parameters for this ore batch.

    Higher Li grade → slightly elevated roast temp for maximum sulfation.
    Higher Ca → lower Na₂SO₄ ratio (avoid wasting reagent on CaSO₄ formation).
    High moisture → note that pre-drying will be required (tracked in bene step).
    """
    # Roast temperature: 930–975 °C
    # Higher Li grade → marginal benefit from higher temp (faster kinetics)
    roast_temp = 950.0 + max(0.0, (composition.li_pct - 0.30) / 0.10) * 5.0
    roast_temp = round(min(980.0, max(920.0, roast_temp)), 0)

    # Na₂SO₄ dose ratio (kg Na₂SO₄ / kg ore): 0.25–0.42
    # POLY (mica) needs less reagent; HEC needs slightly more for full ion saturation
    if composition.clay_type == ClayType.POLY:
        na2so4_ratio = 0.30 + max(0.0, composition.ca_pct - 1.0) * 0.02
    else:
        na2so4_ratio = 0.35 + max(0.0, composition.ca_pct - 1.0) * 0.02
    na2so4_ratio = round(min(0.42, max(0.25, na2so4_ratio)), 3)

    # Water leach L:S ratio (typical 2.0–3.5 L/kg)
    ls_ratio = 2.5 if composition.clay_type == ClayType.POLY else 3.0
    ls_ratio = round(ls_ratio, 1)

    # Beneficiation recovery
    bene_rec = round(_BENE_RECOVERY[composition.clay_type] * 100.0, 1)

    # Extraction recovery (roast + leach, slightly tuned by Ca content)
    ca_penalty = min((max(0.0, composition.ca_pct - _CA_THRESHOLD) * _CA_PENALTY_PER_PCT),
                     _CA_MAX_PENALTY)
    extraction_rec = round((_EXTRACTION_RECOVERY - ca_penalty) * 100.0, 1)

    # K₂SO₄ credit for this batch
    k2so4_credit = calculate_k2so4_credit(composition, 1.0)  # will be scaled by weight in caller

    return OptimizedParams(
        roast_temp_celsius=roast_temp,
        na2so4_ratio=na2so4_ratio,
        water_leach_ls_ratio=ls_ratio,
        bene_recovery_pct=bene_rec,
        extraction_recovery_pct=extraction_rec,
        expected_recovery_pct=round(recovery * 100.0, 1),
        k2so4_credit_usd=round(k2so4_credit, 2),
    )
