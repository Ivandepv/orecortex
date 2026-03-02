/**
 * OreCortex MVP — Core Types
 * Lithium Clay Processing — Bacadéhuachi, Sonora, México
 * Na₂SO₄ sulfation roasting route → Li₂CO₃ product + K₂SO₄ co-product
 * Matches Python API models (snake_case JSON from FastAPI / Pydantic v2)
 */

// ============================================================================
// Enumerations
// ============================================================================

/** Clay mineral type from Bacadéhuachi deposit */
export type ClayType = 'POLY' | 'HEC' | 'MIXED';

export type BatchStatus =
  | 'INCOMING'
  | 'ANALYZING'
  | 'PENDING'
  | 'PROCESSING'
  | 'REJECTED'
  | 'COMPLETED';

/** Na₂SO₄ sulfation roasting plant pipeline */
export type ProcessStage =
  | 'INTAKE'
  | 'XRF_SENSOR'
  | 'DECISION_POINT'
  | 'BENEFICIATION'     // Jaw crusher + ball mill + classifiers
  | 'KILN_ROASTER'      // Rotary kiln at 950 °C (Na₂SO₄ sulfation roasting)
  | 'WATER_LEACH'       // Water leaching of calcine → Li₂SO₄ solution
  | 'EVAPORATION'       // Multi-effect evaporation + Li₂CO₃ crystallisation
  | 'LI_RECOVERY'       // Product finishing + K₂SO₄ by-product packaging
  | 'TAILINGS';

export type DecisionAction = 'PROCESS' | 'REJECT';

export type AlertType = 'INFO' | 'SUCCESS' | 'WARNING' | 'ERROR';

export type EquipmentStatus = 'IDLE' | 'ACTIVE' | 'WARNING' | 'ERROR';

// ============================================================================
// Ore Composition
// ============================================================================

export interface OreComposition {
  li_pct:       number;   // Lithium grade  (wt%)
  k_pct:        number;   // Potassium grade (wt%) — K₂SO₄ co-product (correlated with Li)
  ca_pct:       number;   // Calcium grade  (wt%) — calcite impurity (penalises kiln)
  moisture_pct: number;   // Moisture content (wt%)
  clay_type:    ClayType; // Dominant clay mineral
}

// ============================================================================
// Sensor Reading (XRF + load cell output)
// ============================================================================

export interface SensorReading {
  // Calibrated values — used by AI and economics
  li_pct: number;
  k_pct:  number;
  ca_pct: number;
  // Background minerals — display only
  al_pct: number;
  si_pct: number;
  fe_pct: number;
  moisture_pct:     number;
  weight_tons:      number;
  clay_type:        ClayType;
  // Raw pre-calibration readings
  li_pct_raw: number;
  k_pct_raw:  number;
  ca_pct_raw: number;
  // Sensor metadata
  sensor_quality:   number;   // 0–1
  scan_duration_ms: number;
}

// ============================================================================
// ML Model Prediction
// ============================================================================

export interface AIPrediction {
  action:       DecisionAction;
  confidence:   number;                       // 0–1
  top_features: Record<string, number>;       // feature_name → importance
}

// ============================================================================
// Optimized Process Parameters (Na₂SO₄ roasting route)
// ============================================================================

export interface OptimizedParams {
  roast_temp_celsius:       number;   // Kiln temperature (°C), 920–980
  na2so4_ratio:             number;   // Na₂SO₄ to ore mass ratio (kg/kg), 0.25–0.45
  water_leach_ls_ratio:     number;   // Liquid-to-solid ratio in water leach (L/kg)
  bene_recovery_pct:        number;   // Beneficiation recovery (%)
  extraction_recovery_pct:  number;   // Roast + leach extraction recovery (%)
  expected_recovery_pct:    number;   // Overall = bene × extraction (%)
  k2so4_credit_usd:         number;   // K₂SO₄ co-product credit for this batch (USD/t ore)
}

// ============================================================================
// Phase 2: ML Optimizer Recommendation
// ============================================================================

export interface OptimizerRecommendation {
  // ML-recommended parameters
  reagent_kg_per_t:   number;   // Na₂SO₄ dose (kg/t ore)
  mill_time_hours:    number;   // Beneficiation mill time (h)
  leach_temp_celsius: number;   // Roast temperature (°C)

  // Recovery comparison
  predicted_recovery_pct: number;   // ML prediction with optimal params
  baseline_recovery_pct:  number;   // Phase 1 rule-based formula
  recovery_delta_pct:     number;   // predicted − baseline

  // Economic impact
  acid_penalty_usd_per_t:   number;   // extra cost from Ca/Si mineral penalty (USD/t)
  acid_penalty_total_usd:   number;   // × weight_tons
  updated_process_cost_usd: number;   // original + calcite penalty
  updated_revenue_usd:      number;   // using ML-predicted recovery
  updated_profit_usd:       number;   // full updated economics

  // Verdict
  is_optimizable:        boolean;
  profit_improvement_usd: number;   // projected gain vs rule-based (0 if not optimizable)
  primary_driver:         string;   // "HIGH_CALCIUM" | "SILICA_HARDNESS" | "HIGH_MOISTURE" | "OPTIMAL"
  recommendation_text:    string;
  model_confidence:       number;   // 0–1, average R² of regression models
}

export interface BatchDecision {
  action:               DecisionAction;
  confidence:           number;             // 0–1
  process_cost_usd:     number;
  expected_revenue_usd: number;
  expected_profit_usd:  number;
  reasoning:            string;
  optimized_params:     OptimizedParams | null;
  // Phase 1 AI layer
  ai_prediction:        AIPrediction | null;
  decision_source:      string;             // "AI" | "AI_OVERRIDE" | "ECONOMICS"
  // Phase 2 optimizer (only for PROCESS batches with sensor data)
  optimizer_recommendation: OptimizerRecommendation | null;
}

// ============================================================================
// Ore Batch
// ============================================================================

export interface ProcessingResults {
  actual_recovery_pct: number;
  li_output_kg:        number;
  lce_output_kg:       number;   // Li₂CO₃ equivalent produced (kg)
  k2so4_output_kg:     number;   // K₂SO₄ by-product produced (kg)
  actual_profit_usd:   number;
  processing_time_min: number;
  energy_kwh:          number;
  water_m3:            number;
}

export interface OreBatch {
  id:             string;
  truck_number:   number;
  timestamp:      string;     // ISO datetime string from API
  weight_tons:    number;
  composition:    OreComposition;
  status:         BatchStatus;
  position:       ProcessStage;
  sensor_reading: SensorReading | null;
  decision:       BatchDecision | null;
  results:        ProcessingResults | null;
  display_label:  string;
}

// ============================================================================
// Equipment
// ============================================================================

export interface Equipment {
  id:              ProcessStage;
  name:            string;
  status:          EquipmentStatus;
  parameters:      Record<string, number | string>;  // flat key→value from API
  active_batch_id: string | null;
}

// ============================================================================
// KPIs
// ============================================================================

export interface PlantKPIs {
  total_savings_usd:  number;   // USD saved by rejecting unprofitable batches
  total_profit_usd:   number;   // cumulative profit from processed batches
  batches_processed:  number;
  batches_rejected:   number;
  avg_recovery_pct:   number;   // average Li recovery %
  throughput_t_per_h: number;
  energy_used_kwh:    number;
  water_used_m3:      number;
  reject_rate_pct:    number;   // computed by API
  total_batches:      number;   // computed by API
}

// ============================================================================
// Simulation State (mirrors Python SimulationState)
// ============================================================================

export interface SimulationState {
  batches:          OreBatch[];
  equipment:        Equipment[];
  kpis:             PlantKPIs;
  alerts:           Alert[];
  current_decision: BatchDecision | null;
  is_running:       boolean;
  speed:            number;
}

// ============================================================================
// Alert
// ============================================================================

export interface Alert {
  id:        string;
  type:      AlertType;
  message:   string;
  timestamp: string;       // ISO datetime string from API
  batch_id:  string | null;
}
