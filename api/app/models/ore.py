"""
Pydantic models for OreCortex lithium clay processing simulation.

Based on Bacadéhuachi, Sonora (Mexico) deposit studies:
  - Na₂SO₄ sulfation roasting at 950 °C
  - Water leaching of Li₂SO₄ → Li₂CO₃ precipitation
  - K₂SO₄ co-product credit
  - Two clay zones: Lower Clay (Polylithionite) + Upper Clay (Hectorite)
"""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, computed_field


# ---------------------------------------------------------------------------
# Enumerations
# ---------------------------------------------------------------------------

class ClayType(str, Enum):
    """
    Clay mineralogy of the Bacadéhuachi deposit.
    POLY  – Polylithionite (mica, Lower Clay) — higher Li grade, better bene recovery
    HEC   – Hectorite (smectite, Upper Clay)  — lower Li grade, standard recovery
    MIXED – Transitional zone blending both types
    """
    POLY  = "POLY"    # Polylithionite mica — Lower Clay zone
    HEC   = "HEC"     # Hectorite smectite — Upper Clay zone
    MIXED = "MIXED"   # Transitional blend


class BatchStatus(str, Enum):
    INCOMING   = "INCOMING"
    ANALYZING  = "ANALYZING"
    PENDING    = "PENDING"
    PROCESSING = "PROCESSING"
    REJECTED   = "REJECTED"
    COMPLETED  = "COMPLETED"


class ProcessStage(str, Enum):
    """Na₂SO₄ sulfation roasting process pipeline (Sonora)."""
    INTAKE          = "INTAKE"
    XRF_SENSOR      = "XRF_SENSOR"
    DECISION_POINT  = "DECISION_POINT"
    BENEFICIATION   = "BENEFICIATION"   # crushing + grinding + classification
    KILN_ROASTER    = "KILN_ROASTER"    # Na₂SO₄ roast at 950 °C
    WATER_LEACH     = "WATER_LEACH"     # water leaching of calcine
    EVAPORATION     = "EVAPORATION"     # evaporation + Li₂CO₃ precipitation
    LI_RECOVERY     = "LI_RECOVERY"     # product finishing + K₂SO₄ by-product
    TAILINGS        = "TAILINGS"


class DecisionAction(str, Enum):
    PROCESS = "PROCESS"
    REJECT  = "REJECT"


class AlertType(str, Enum):
    INFO    = "INFO"
    SUCCESS = "SUCCESS"
    WARNING = "WARNING"
    ERROR   = "ERROR"


class EquipmentStatus(str, Enum):
    IDLE    = "IDLE"
    ACTIVE  = "ACTIVE"
    WARNING = "WARNING"
    ERROR   = "ERROR"


# ---------------------------------------------------------------------------
# Core composition
# ---------------------------------------------------------------------------

class OreComposition(BaseModel):
    """
    Elemental / mineralogical composition of an ore batch from XRF scan.

    Li grade thresholds (Bacadéhuachi, at $20k/t Li₂CO₃, 69.8% recovery):
      Lower Clay (POLY): 0.25–0.43% Li — typically profitable
      Upper Clay (HEC):  0.19–0.28% Li — borderline; ~40% below breakeven
      Economic cutoff:   ≈ 0.24% Li (mine reserve cutoff 1,200–1,800 ppm)

    K is a co-product (K₂SO₄): correlated with Li, 0.8–1.8% range.
    Ca (calcite) slightly penalizes roast efficiency.
    """
    li_pct:       float = Field(..., ge=0.0, le=5.0,  description="Lithium grade (wt%)")
    k_pct:        float = Field(..., ge=0.0, le=5.0,  description="Potassium grade (wt%) — K₂SO₄ co-product")
    ca_pct:       float = Field(..., ge=0.0, le=15.0, description="Calcium grade (wt%) — calcite impurity")
    moisture_pct: float = Field(default=8.0, ge=0.0, le=35.0, description="Moisture content (wt%)")
    clay_type:    ClayType = Field(..., description="Dominant clay mineral type")


# ---------------------------------------------------------------------------
# Sensor reading (XRF + load cell output)
# ---------------------------------------------------------------------------

class SensorReading(BaseModel):
    """
    Realistic XRF sensor output with instrument noise.

    Raw values include Gaussian noise (4% relative for Li, 2% for K/Ca).
    Calibrated values apply a matrix-correction factor (~1% residual error).
    Background elements (Al, Si, Fe) are display-only and not used in decisions.
    """
    # Calibrated values — used by AI and economics models
    li_pct: float = Field(..., description="Calibrated Li reading (wt%)")
    k_pct:  float = Field(..., description="Calibrated K reading (wt%)")
    ca_pct: float = Field(..., description="Calibrated Ca reading (wt%)")

    # Background minerals — display only
    al_pct: float = Field(..., description="Aluminium (wt%) — aluminosilicate matrix")
    si_pct: float = Field(..., description="Silicon (wt%) — silica matrix")
    fe_pct: float = Field(..., description="Iron (wt%) — iron oxide")

    moisture_pct: float = Field(..., description="Moisture from infrared sensor (wt%)")
    weight_tons:  float = Field(..., description="Batch weight from load cell (t)")
    clay_type:    ClayType = Field(..., description="Clay type from NIR classifier")

    # Raw pre-calibration readings
    li_pct_raw: float = Field(..., description="Raw XRF Li reading before calibration")
    k_pct_raw:  float = Field(..., description="Raw XRF K reading before calibration")
    ca_pct_raw: float = Field(..., description="Raw XRF Ca reading before calibration")

    # Sensor metadata
    sensor_quality:   float = Field(..., ge=0.0, le=1.0, description="Scan quality score 0–1")
    scan_duration_ms: int   = Field(..., description="XRF scan duration (ms)")


# ---------------------------------------------------------------------------
# AI model prediction (sklearn output)
# ---------------------------------------------------------------------------

class AIPrediction(BaseModel):
    """
    Raw output from the GradientBoostingClassifier ML model.
    Separate from the final BatchDecision — decision_source records who won.
    """
    action:       DecisionAction
    confidence:   float = Field(..., ge=0.0, le=1.0, description="Model confidence (max class prob)")
    top_features: dict[str, float] = Field(
        default_factory=dict,
        description="Feature importances from the trained model",
    )


# ---------------------------------------------------------------------------
# Optimized process parameters — Na₂SO₄ roasting route
# ---------------------------------------------------------------------------

class OptimizedParams(BaseModel):
    """
    Process parameters recommended by the AI for this specific ore batch.
    Based on Na₂SO₄ sulfation roasting at 950 °C (Sonora process route).
    """
    roast_temp_celsius:      float = Field(..., description="Kiln roast temperature (°C), 900–980 °C")
    na2so4_ratio:            float = Field(..., description="Na₂SO₄ to ore mass ratio (kg/kg), 0.25–0.45")
    water_leach_ls_ratio:    float = Field(..., description="Liquid-to-solid ratio in water leach (L/kg)")
    bene_recovery_pct:       float = Field(..., description="Beneficiation recovery — fines removed (%)")
    extraction_recovery_pct: float = Field(..., description="Roast + leach extraction recovery (%)")
    expected_recovery_pct:   float = Field(..., description="Overall recovery = bene × extraction (%)")
    k2so4_credit_usd:        float = Field(..., description="K₂SO₄ co-product credit for this batch (USD)")


# ---------------------------------------------------------------------------
# Phase 2: ML optimizer recommendation
# ---------------------------------------------------------------------------

class OptimizerRecommendation(BaseModel):
    """
    Phase 2 ML optimizer output: regression-predicted optimal processing parameters.
    Compares ML-optimized route vs rule-based baseline for this ore batch.
    """
    # ML-recommended parameters
    reagent_kg_per_t:     float = Field(..., description="ML-predicted Na₂SO₄ dose (kg/t ore)")
    mill_time_hours:      float = Field(..., description="ML-predicted beneficiation milling time (h)")
    leach_temp_celsius:   float = Field(..., description="ML-predicted roast temperature (°C)")

    # Recovery comparison
    predicted_recovery_pct: float = Field(..., description="ML-predicted Li recovery with optimal params (%)")
    baseline_recovery_pct:  float = Field(..., description="Phase 1 rule-based recovery (%)")
    recovery_delta_pct:     float = Field(..., description="predicted_recovery_pct − baseline_recovery_pct")

    # Economic impact of optimization
    acid_penalty_usd_per_t:   float = Field(..., description="Extra cost from Ca/Al calcite penalty (USD/t)")
    acid_penalty_total_usd:   float = Field(..., description="Total calcite penalty × weight_tons (USD)")
    updated_process_cost_usd: float = Field(..., description="Original process cost + calcite penalty (USD)")
    updated_revenue_usd:      float = Field(..., description="Revenue using ML-predicted recovery (USD)")
    updated_profit_usd:       float = Field(..., description="updated_revenue − updated_process_cost (USD)")

    # Optimization verdict
    is_optimizable:        bool  = Field(..., description="True = ML finds better params with profit gain ≥ $20")
    profit_improvement_usd: float = Field(..., description="Projected gain vs rule-based params (0 if not optimizable)")
    primary_driver:         str   = Field(..., description="HIGH_CALCIUM | SILICA_HARDNESS | HIGH_MOISTURE | OPTIMAL")
    recommendation_text:    str   = Field(..., description="Human-readable operator summary")
    model_confidence:       float = Field(..., ge=0.0, le=1.0, description="Average R² of regression models (0–1)")


# ---------------------------------------------------------------------------
# AI decision output
# ---------------------------------------------------------------------------

class BatchDecision(BaseModel):
    """
    Full economic analysis and PROCESS / REJECT decision for one ore batch.
    """
    action:     DecisionAction
    confidence: float = Field(..., ge=0.0, le=1.0, description="Decision confidence 0–1")

    # Economics
    process_cost_usd:    float = Field(..., description="Total processing cost (USD)")
    expected_revenue_usd: float = Field(..., description="Expected Li₂CO₃ + K₂SO₄ revenue (USD)")
    expected_profit_usd:  float = Field(..., description="Expected profit/loss (USD)")

    # Details
    reasoning:        str = Field(..., description="Human-readable explanation")
    optimized_params: Optional[OptimizedParams] = Field(
        default=None,
        description="Only set when action == PROCESS",
    )

    # AI layer (Phase 1)
    ai_prediction:   Optional[AIPrediction] = Field(
        default=None,
        description="Raw ML model output (before threshold / economics override)",
    )
    decision_source: str = Field(
        default="ECONOMICS",
        description="Who made the final call: AI | AI_OVERRIDE | ECONOMICS",
    )

    # Phase 2: process optimizer (only set when action == PROCESS and sensor reading present)
    optimizer_recommendation: Optional[OptimizerRecommendation] = Field(
        default=None,
        description="ML regression optimizer output — advisory only, never changes PROCESS/REJECT",
    )


# ---------------------------------------------------------------------------
# Processing results (post-processing outcome)
# ---------------------------------------------------------------------------

class ProcessingResults(BaseModel):
    """Actual outcomes after processing a batch through the plant."""
    actual_recovery_pct: float
    li_output_kg:        float
    lce_output_kg:       float   # Li₂CO₃ equivalent produced
    k2so4_output_kg:     float   # K₂SO₄ by-product produced
    actual_profit_usd:   float
    processing_time_min: float
    energy_kwh:          float
    water_m3:            float


# ---------------------------------------------------------------------------
# Ore batch (lifecycle entity)
# ---------------------------------------------------------------------------

class OreBatch(BaseModel):
    """
    An ore batch moving through the processing plant pipeline.
    Mirrors the OreBatch TypeScript type in the frontend.
    """
    id:           str      = Field(default_factory=lambda: str(uuid.uuid4()))
    truck_number: int
    timestamp:    datetime = Field(default_factory=datetime.utcnow)
    weight_tons:  float    = Field(..., ge=1.0, description="Batch weight (dry tonnes)")

    composition: OreComposition

    status:   BatchStatus = BatchStatus.INCOMING
    position: ProcessStage = ProcessStage.INTAKE

    sensor_reading: Optional[SensorReading]  = None
    decision:       Optional[BatchDecision]  = None
    results:        Optional[ProcessingResults] = None

    @computed_field  # type: ignore[misc]
    @property
    def display_label(self) -> str:
        return f"Truck #{self.truck_number} · {self.weight_tons:.1f} t"


# ---------------------------------------------------------------------------
# Plant-wide KPIs
# ---------------------------------------------------------------------------

class PlantKPIs(BaseModel):
    """Aggregate performance metrics for the current simulation session."""
    total_savings_usd:  float = 0.0        # Money saved by rejecting unprofitable batches
    total_profit_usd:   float = 0.0        # Cumulative profit from processed batches
    batches_processed:  int   = 0
    batches_rejected:   int   = 0
    avg_recovery_pct:   float = 0.0
    throughput_t_per_h: float = 0.0
    energy_used_kwh:    float = 0.0
    water_used_m3:      float = 0.0

    @computed_field  # type: ignore[misc]
    @property
    def reject_rate_pct(self) -> float:
        total = self.batches_processed + self.batches_rejected
        if total == 0:
            return 0.0
        return round(self.batches_rejected / total * 100, 1)

    @computed_field  # type: ignore[misc]
    @property
    def total_batches(self) -> int:
        return self.batches_processed + self.batches_rejected


# ---------------------------------------------------------------------------
# Alert
# ---------------------------------------------------------------------------

class Alert(BaseModel):
    id:        str      = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    type:      AlertType
    message:   str
    batch_id:  Optional[str] = None


# ---------------------------------------------------------------------------
# Equipment
# ---------------------------------------------------------------------------

class Equipment(BaseModel):
    id:              ProcessStage
    name:            str
    status:          EquipmentStatus = EquipmentStatus.IDLE
    parameters:      dict[str, float | str] = Field(default_factory=dict)
    active_batch_id: Optional[str] = None


# ---------------------------------------------------------------------------
# API request / response schemas
# ---------------------------------------------------------------------------

class AnalyzeRequest(BaseModel):
    """Request body for POST /batches/analyze"""
    composition:  OreComposition
    weight_tons:  float = Field(..., ge=1.0)
    truck_number: int   = Field(default=1)


class SimulationState(BaseModel):
    """Full simulation state snapshot (used by WebSocket and REST)"""
    batches:          list[OreBatch]
    equipment:        list[Equipment]
    kpis:             PlantKPIs
    alerts:           list[Alert]
    current_decision: Optional[BatchDecision] = None
    is_running:       bool = False
    speed:            float = 1.0
