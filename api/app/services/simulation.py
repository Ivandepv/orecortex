"""
Simulation engine for OreCortex — Bacadéhuachi, Sonora.

Generates realistic ore batches drawn from the Bacadéhuachi clay-lithium deposit
distribution, advances them through the Na₂SO₄ sulfation roasting plant pipeline,
and maintains running KPI state.

Deposit geology (two clay zones):
  Lower Clay — Polylithionite (mica): 0.25–0.43% Li, higher bene recovery (72%)
  Upper Clay — Hectorite (smectite):  0.19–0.28% Li, standard recovery (69.8%)
  Transitional (Mixed):               0.22–0.38% Li, 70.5% recovery

Economic breakeven: ≈ 0.24% Li  → target reject rate ≈ 20–30% (from HEC zone batches)
"""

from __future__ import annotations

import random
import uuid
from datetime import datetime

from app.models.ore import (
    Alert,
    AlertType,
    BatchStatus,
    ClayType,
    Equipment,
    EquipmentStatus,
    OreBatch,
    OreComposition,
    PlantKPIs,
    ProcessStage,
    ProcessingResults,
    SensorReading,
)
from app.services.decision import analyse_batch
from app.services.economics import calculate_k2so4_credit, calculate_total_consumption
from app.services.sensor_simulator import simulate_xrf_scan

# ---------------------------------------------------------------------------
# Ore composition distributions (Bacadéhuachi deposit — two clay zones)
# ---------------------------------------------------------------------------

_CLAY_WEIGHTS = {
    ClayType.POLY:  0.35,   # Lower Clay (Polylithionite mica)
    ClayType.HEC:   0.45,   # Upper Clay (Hectorite smectite)
    ClayType.MIXED: 0.20,   # Transitional / interbedded zone
}

# Li grade distribution per clay type (min, max wt%)
# POLY (Lower Clay): 0.25–0.43%  — all above economic cutoff ~0.24%
# HEC  (Upper Clay): 0.19–0.28%  — ~40% batches below cutoff → ~18% overall reject
# MIXED:             0.22–0.38%  — mostly above cutoff
_LI_RANGE: dict[ClayType, tuple[float, float]] = {
    ClayType.POLY:  (0.25, 0.43),
    ClayType.HEC:   (0.19, 0.28),
    ClayType.MIXED: (0.22, 0.38),
}

# K/Li ratio range (K correlated with Li in both mica and hectorite)
_K_LI_RATIO_RANGE = (3.5, 6.5)   # K typically 3.5–6.5× Li grade

# ---------------------------------------------------------------------------
# Showcase batches — first 3 trucks always follow this scripted sequence
# ---------------------------------------------------------------------------
# Gives the investor/operator demo a guaranteed opening narrative:
#   Truck 1 → REJECT   (HEC low-grade, below economic cutoff)
#   Truck 2 → PROCESS  (POLY high-grade, strongly profitable)
#   Truck 3 → PROCESS  (HEC borderline — demonstrates AI value at the margin)

_SHOWCASE_BATCHES: list[dict] = [
    # ── Truck 1: REJECT ──────────────────────────────────────────────────────
    # HEC clay, 0.19% Li — below economic cutoff of ~0.24%.
    # Revenue $4,405 < Cost $5,580 → loss -$1,175 → REJECT
    {
        "composition": dict(
            li_pct=0.19, k_pct=0.82, ca_pct=1.8,
            moisture_pct=12.0, clay_type=ClayType.HEC,
        ),
        "weight_tons": 30.0,
        "al_pct": 10.5, "si_pct": 31.0, "fe_pct": 2.4,
    },
    # ── Truck 2: PROCESS (solidly profitable) ──────────────────────────────
    # POLY clay, 0.38% Li, K=1.82% — excellent Li₂CO₃ + K₂SO₄ economics.
    # Revenue $8,471 > Cost $5,208 → profit +$3,263 → PROCESS
    {
        "composition": dict(
            li_pct=0.38, k_pct=1.82, ca_pct=1.2,
            moisture_pct=8.0, clay_type=ClayType.POLY,
        ),
        "weight_tons": 28.0,
        "al_pct": 9.0, "si_pct": 26.0, "fe_pct": 1.8,
    },
    # ── Truck 3: PROCESS (borderline — AI insight valuable) ──────────────
    # HEC clay, 0.27% Li, K=1.24% — just above breakeven.
    # Revenue $6,660 > Cost $5,952 → profit +$708 → PROCESS (marginal)
    # High Si (34%) → ML optimizer recommends extended bene time for better liberation.
    {
        "composition": dict(
            li_pct=0.27, k_pct=1.24, ca_pct=2.8,
            moisture_pct=10.0, clay_type=ClayType.HEC,
        ),
        "weight_tons": 32.0,
        "al_pct": 11.0, "si_pct": 34.0, "fe_pct": 2.8,
    },
]

# Pipeline stage order (Na₂SO₄ roasting route)
_PROCESS_STAGES = [
    ProcessStage.INTAKE,
    ProcessStage.XRF_SENSOR,
    ProcessStage.DECISION_POINT,
    ProcessStage.BENEFICIATION,
    ProcessStage.KILN_ROASTER,
    ProcessStage.WATER_LEACH,
    ProcessStage.EVAPORATION,
    ProcessStage.LI_RECOVERY,
]
_STAGE_AFTER_DECISION_PROCESS = ProcessStage.BENEFICIATION
_STAGE_REJECT = ProcessStage.TAILINGS

_global_truck_counter = 0


def _next_truck() -> int:
    global _global_truck_counter
    _global_truck_counter += 1
    return _global_truck_counter


def generate_ore_batch(truck_number: int | None = None) -> OreBatch:
    """
    Generate a random ore batch sampled from Bacadéhuachi-like distributions.

    betavariate(2, 2.5) → slight negative skew → realistic mix including ~20–25%
    batches below the economic cutoff (from HEC zone).
    K content correlated with Li (both hosted in clay mineral structure).
    """
    if truck_number is None:
        truck_number = _next_truck()

    clay_type = random.choices(
        list(_CLAY_WEIGHTS.keys()),
        weights=list(_CLAY_WEIGHTS.values()),
        k=1,
    )[0]

    li_min, li_max = _LI_RANGE[clay_type]
    li_pct = round(random.betavariate(2, 2.5) * (li_max - li_min) + li_min, 3)

    # K correlated with Li (3.5–6.5× ratio, with some scatter)
    k_li_ratio = random.uniform(*_K_LI_RATIO_RANGE)
    k_pct = round(max(0.5, li_pct * k_li_ratio + random.gauss(0.0, 0.05)), 2)

    # Ca (calcite impurity) varies independently
    ca_pct = round(random.uniform(0.5, 3.5), 2)

    # Moisture varies with season and ore stockpile exposure
    moisture_pct = round(random.uniform(5.0, 20.0), 1)

    weight_tons = round(random.uniform(22.0, 42.0), 1)

    composition = OreComposition(
        li_pct=li_pct,
        k_pct=k_pct,
        ca_pct=ca_pct,
        moisture_pct=moisture_pct,
        clay_type=clay_type,
    )

    return OreBatch(
        truck_number=truck_number,
        weight_tons=weight_tons,
        composition=composition,
    )


def _make_showcase_sensor(
    comp: OreComposition,
    weight_tons: float,
    al_pct: float,
    si_pct: float,
    fe_pct: float,
) -> SensorReading:
    """
    Build a realistic SensorReading for a showcase batch with controlled background minerals.
    Applies small random noise to Li/K/Ca so it looks like a real XRF reading.
    """
    li_cal   = round(comp.li_pct * random.gauss(1.0, 0.015), 4)
    k_cal    = round(comp.k_pct  * random.gauss(1.0, 0.010), 3)
    ca_cal   = round(comp.ca_pct * random.gauss(1.0, 0.010), 3)
    li_raw   = round(comp.li_pct * random.gauss(1.0, 0.040), 4)
    k_raw    = round(comp.k_pct  * random.gauss(1.0, 0.015), 3)
    ca_raw   = round(comp.ca_pct * random.gauss(1.0, 0.020), 3)
    moisture = round(comp.moisture_pct + random.gauss(0.0, 0.4), 1)
    weight   = round(weight_tons * random.gauss(1.0, 0.002), 1)

    return SensorReading(
        li_pct=max(0.001, li_cal),
        k_pct=max(0.01,  k_cal),
        ca_pct=max(0.01,  ca_cal),
        al_pct=al_pct,
        si_pct=si_pct,
        fe_pct=fe_pct,
        moisture_pct=max(2.0, min(28.0, moisture)),
        weight_tons=max(1.0, weight),
        clay_type=comp.clay_type,
        li_pct_raw=max(0.001, li_raw),
        k_pct_raw=max(0.01,  k_raw),
        ca_pct_raw=max(0.01,  ca_raw),
        sensor_quality=round(random.uniform(0.94, 0.99), 3),
        scan_duration_ms=random.randint(2_400, 3_200),
    )


def simulate_processing_result(batch: OreBatch) -> ProcessingResults:
    """
    Apply variance to expected recovery to produce actual processing results.
    ±8% variance on overall recovery is realistic for kiln-scale operations.
    """
    from app.config import settings

    if batch.decision is None or batch.decision.optimized_params is None:
        raise ValueError("Batch has no PROCESS decision / optimized params.")

    params = batch.decision.optimized_params
    expected_recovery_frac = params.expected_recovery_pct / 100.0

    # Plant-scale variance: ±8%
    actual_recovery_frac = expected_recovery_frac * random.uniform(0.92, 1.08)
    actual_recovery_frac = max(0.40, min(0.85, actual_recovery_frac))

    li_kg_in_ore  = (batch.composition.li_pct / 100.0) * batch.weight_tons * 1_000.0
    li_output_kg  = round(li_kg_in_ore * actual_recovery_frac, 2)
    lce_output_kg = round(li_output_kg * settings.lce_factor, 2)

    # K₂SO₄ by-product (all K in ore reports to K₂SO₄ during roasting)
    k_kg          = (batch.composition.k_pct / 100.0) * batch.weight_tons * 1_000.0
    k2so4_output_kg = round(k_kg * settings.k2so4_conversion, 2)

    # Revenue using actual recovery
    lce_revenue = (lce_output_kg / 1_000.0) * settings.li2co3_price_usd_per_t
    k_credit    = calculate_k2so4_credit(batch.composition, batch.weight_tons)
    revenue     = round(lce_revenue + k_credit, 2)
    actual_profit = round(revenue - batch.decision.process_cost_usd, 2)

    energy_kwh, water_m3 = calculate_total_consumption(batch.weight_tons)

    # Processing time: beneficiation ~2h + kiln ~4h + leach ~3h + evaporation ~6h → ~15h
    # variance ±15%
    processing_time_min = round(
        15.0 * 60.0 * random.uniform(0.85, 1.15), 1
    )

    return ProcessingResults(
        actual_recovery_pct=round(actual_recovery_frac * 100.0, 1),
        li_output_kg=li_output_kg,
        lce_output_kg=lce_output_kg,
        k2so4_output_kg=k2so4_output_kg,
        actual_profit_usd=actual_profit,
        processing_time_min=processing_time_min,
        energy_kwh=energy_kwh,
        water_m3=water_m3,
    )


# ---------------------------------------------------------------------------
# Equipment initialisation
# ---------------------------------------------------------------------------

def create_initial_equipment() -> list[Equipment]:
    """
    Return equipment list with nameplate / idle parameters.
    Na₂SO₄ sulfation roasting plant equipment (Bacadéhuachi configuration):
      Beneficiation : jaw crusher + ball mill + classifiers
      Kiln Roaster  : rotary kiln (950 °C, natural gas fired)
      Water Leach   : agitated leach tanks
      Evaporation   : multi-effect evaporators + Li₂CO₃ crystallisers
      Li Recovery   : filtration, drying, packaging + K₂SO₄ by-product
    """
    return [
        Equipment(
            id=ProcessStage.INTAKE,
            name="Feed Conveyor",
            parameters={"feed_rate_t_h": 0.0, "power_kw": 30.0, "belt_m_s": 1.2},
        ),
        Equipment(
            id=ProcessStage.XRF_SENSOR,
            name="Olympus Vanta XRF",
            parameters={"scan_s": 0.0, "power_w": 0.0, "accuracy_pct": 99.4},
        ),
        Equipment(
            id=ProcessStage.DECISION_POINT,
            name="AI Decision Unit",
            parameters={"confidence_pct": 0.0, "latency_ms": 0.0, "threshold_pct": 90.0},
        ),
        Equipment(
            id=ProcessStage.BENEFICIATION,
            name="Jaw Crusher + Ball Mill",
            parameters={"throughput_t_h": 0.0, "power_kw": 0.0, "p80_um": 75.0},
        ),
        Equipment(
            id=ProcessStage.KILN_ROASTER,
            name="Rotary Kiln (950 °C)",
            parameters={"temp_c": 0.0, "na2so4_ratio": 0.0, "power_kw": 0.0},
        ),
        Equipment(
            id=ProcessStage.WATER_LEACH,
            name="Agitated Leach Tanks",
            parameters={"ls_ratio": 0.0, "duration_h": 0.0, "temp_c": 0.0},
        ),
        Equipment(
            id=ProcessStage.EVAPORATION,
            name="Multi-Effect Evaporators",
            parameters={"evap_rate_t_h": 0.0, "power_kw": 0.0, "crystals_pct": 0.0},
        ),
        Equipment(
            id=ProcessStage.LI_RECOVERY,
            name="Li₂CO₃ Recovery & K₂SO₄",
            parameters={"lce_output_kg_h": 0.0, "k2so4_output_kg_h": 0.0, "purity_pct": 99.5},
        ),
        Equipment(
            id=ProcessStage.TAILINGS,
            name="Tailings Management",
            parameters={"tonnage_t": 0.0, "belt_m_s": 0.8},
        ),
    ]


# ---------------------------------------------------------------------------
# KPI updater
# ---------------------------------------------------------------------------

def update_kpis(kpis: PlantKPIs, batch: OreBatch) -> PlantKPIs:
    """Return updated KPIs after a batch reaches terminal state."""
    if batch.status == BatchStatus.REJECTED and batch.decision:
        avoided_loss = abs(min(batch.decision.expected_profit_usd, 0.0))
        kpis = kpis.model_copy(
            update={
                "total_savings_usd": round(kpis.total_savings_usd + avoided_loss, 2),
                "batches_rejected": kpis.batches_rejected + 1,
            }
        )

    elif batch.status == BatchStatus.COMPLETED and batch.results:
        r = batch.results
        total_processed = kpis.batches_processed + 1
        new_avg_recovery = round(
            (kpis.avg_recovery_pct * kpis.batches_processed + r.actual_recovery_pct)
            / total_processed,
            1,
        )
        throughput = round((total_processed * 30.0) / (total_processed * 0.5), 1)
        kpis = kpis.model_copy(
            update={
                "total_profit_usd": round(kpis.total_profit_usd + r.actual_profit_usd, 2),
                "batches_processed": total_processed,
                "avg_recovery_pct": new_avg_recovery,
                "throughput_t_per_h": throughput,
                "energy_used_kwh": round(kpis.energy_used_kwh + r.energy_kwh, 1),
                "water_used_m3": round(kpis.water_used_m3 + r.water_m3, 2),
            }
        )

    return kpis


# ---------------------------------------------------------------------------
# Simulation session (stateful, used by WebSocket)
# ---------------------------------------------------------------------------

class SimulationSession:
    """
    In-memory simulation session.
    Manages a running ore-processing simulation for one connected client.
    """

    def __init__(self) -> None:
        self.is_running = False
        self.speed = 1.0
        self.batches: list[OreBatch] = []
        self.equipment: list[Equipment] = create_initial_equipment()
        self.kpis = PlantKPIs()
        self.alerts: list[Alert] = []
        self._truck_counter = 0
        self._max_alerts = 20
        self._tailings_tonnage = 0.0

    def reset(self) -> None:
        self.is_running = False
        self.batches = []
        self.equipment = create_initial_equipment()
        self.kpis = PlantKPIs()
        self.alerts = []
        self._truck_counter = 0
        self._tailings_tonnage = 0.0

    # ------------------------------------------------------------------
    # Batch lifecycle
    # ------------------------------------------------------------------

    def spawn_batch(self) -> OreBatch:
        self._truck_counter += 1
        truck_num = self._truck_counter

        showcase_idx = truck_num - 1  # 0-based
        if showcase_idx < len(_SHOWCASE_BATCHES):
            cfg         = _SHOWCASE_BATCHES[showcase_idx]
            composition = OreComposition(**cfg["composition"])
            weight      = cfg["weight_tons"]
            sensor      = _make_showcase_sensor(
                comp=composition,
                weight_tons=weight,
                al_pct=cfg["al_pct"],
                si_pct=cfg["si_pct"],
                fe_pct=cfg["fe_pct"],
            )
            batch = OreBatch(
                truck_number=truck_num,
                weight_tons=weight,
                composition=composition,
                sensor_reading=sensor,   # pre-set → XRF stage will skip re-scan
            )
        else:
            batch = generate_ore_batch(truck_number=truck_num)

        self.batches.append(batch)
        self._add_alert(
            AlertType.INFO,
            f"Truck #{batch.truck_number} arrived · {batch.weight_tons} t · "
            f"{batch.composition.clay_type.value} clay · "
            f"Li {batch.composition.li_pct:.3f}% · K {batch.composition.k_pct:.2f}%",
            batch_id=batch.id,
        )
        return batch

    def advance_batch(self, batch: OreBatch) -> OreBatch:
        """Move one batch forward by one pipeline stage."""
        idx = next((i for i, b in enumerate(self.batches) if b.id == batch.id), None)
        if idx is None:
            return batch

        updated = self._step(batch)
        self.batches[idx] = updated

        self._update_equipment_status()

        return updated

    def _step(self, batch: OreBatch) -> OreBatch:
        stage = batch.position

        if stage == ProcessStage.INTAKE:
            return batch.model_copy(
                update={"position": ProcessStage.XRF_SENSOR, "status": BatchStatus.ANALYZING}
            )

        if stage == ProcessStage.XRF_SENSOR:
            if batch.sensor_reading is None:
                sensor_reading = simulate_xrf_scan(batch.composition, batch.weight_tons)
            else:
                sensor_reading = batch.sensor_reading
            return batch.model_copy(
                update={
                    "position": ProcessStage.DECISION_POINT,
                    "sensor_reading": sensor_reading,
                }
            )

        if stage == ProcessStage.DECISION_POINT:
            if batch.decision is None:
                if batch.sensor_reading is not None:
                    sr = batch.sensor_reading
                    sensor_comp = OreComposition(
                        li_pct=sr.li_pct,
                        k_pct=sr.k_pct,
                        ca_pct=sr.ca_pct,
                        moisture_pct=sr.moisture_pct,
                        clay_type=sr.clay_type,
                    )
                    decision = analyse_batch(sensor_comp, sr.weight_tons, sr)
                else:
                    decision = analyse_batch(batch.composition, batch.weight_tons)
                return batch.model_copy(
                    update={
                        "decision": decision,
                        "status": BatchStatus.PENDING,
                        # position stays DECISION_POINT — frontend sees it here
                    }
                )

            decision = batch.decision
            if decision.action.value == "REJECT":
                self._tailings_tonnage += batch.weight_tons
                self._add_alert(
                    AlertType.WARNING,
                    f"Truck #{batch.truck_number} REJECTED · Li {batch.composition.li_pct:.3f}% "
                    f"({batch.composition.clay_type.value}) · Loss ${decision.expected_profit_usd:+,.0f}",
                    batch_id=batch.id,
                )
                updated = batch.model_copy(
                    update={
                        "status": BatchStatus.REJECTED,
                        "position": ProcessStage.TAILINGS,
                    }
                )
                self.kpis = update_kpis(self.kpis, updated)
                return updated
            else:
                self._add_alert(
                    AlertType.SUCCESS,
                    f"Truck #{batch.truck_number} approved → KILN · Li {batch.composition.li_pct:.3f}% "
                    f"({batch.composition.clay_type.value}) · Expected profit ${decision.expected_profit_usd:+,.0f}",
                    batch_id=batch.id,
                )
                return batch.model_copy(
                    update={
                        "status": BatchStatus.PROCESSING,
                        "position": ProcessStage.BENEFICIATION,
                    }
                )

        if stage == ProcessStage.BENEFICIATION:
            return batch.model_copy(update={"position": ProcessStage.KILN_ROASTER})

        if stage == ProcessStage.KILN_ROASTER:
            return batch.model_copy(update={"position": ProcessStage.WATER_LEACH})

        if stage == ProcessStage.WATER_LEACH:
            return batch.model_copy(update={"position": ProcessStage.EVAPORATION})

        if stage == ProcessStage.EVAPORATION:
            return batch.model_copy(update={"position": ProcessStage.LI_RECOVERY})

        if stage == ProcessStage.LI_RECOVERY:
            results = simulate_processing_result(batch)
            updated = batch.model_copy(
                update={
                    "results": results,
                    "status": BatchStatus.COMPLETED,
                }
            )
            self.kpis = update_kpis(self.kpis, updated)
            self._add_alert(
                AlertType.SUCCESS,
                f"Truck #{batch.truck_number} completed · "
                f"{results.lce_output_kg:.1f} kg Li₂CO₃ + {results.k2so4_output_kg:.0f} kg K₂SO₄ · "
                f"Profit ${results.actual_profit_usd:+,.0f}",
                batch_id=batch.id,
            )
            return updated

        # Terminal stages: no further movement
        return batch

    # ------------------------------------------------------------------
    # Equipment sync
    # ------------------------------------------------------------------

    def _update_equipment_status(self) -> None:
        stage_to_batch: dict[ProcessStage, OreBatch] = {}
        for b in self.batches:
            if b.status in (BatchStatus.PROCESSING, BatchStatus.ANALYZING, BatchStatus.PENDING):
                stage_to_batch[b.position] = b

        for eq in self.equipment:
            batch = stage_to_batch.get(eq.id)
            if batch is not None:
                eq.status = EquipmentStatus.ACTIVE
                eq.active_batch_id = batch.id
                eq.parameters = self._live_params(eq.id, batch)
            else:
                eq.status = EquipmentStatus.IDLE
                eq.active_batch_id = None
                eq.parameters = self._idle_params(eq.id)

    def _live_params(self, stage: ProcessStage, batch: OreBatch) -> dict[str, float | str]:
        """Real-time operating parameters when a batch is at this stage."""
        wt = batch.weight_tons
        op = batch.decision.optimized_params if batch.decision else None
        roast_temp   = op.roast_temp_celsius      if op else 950.0
        na2so4_ratio = op.na2so4_ratio            if op else 0.33
        ls_ratio     = op.water_leach_ls_ratio    if op else 2.5
        recovery     = (op.expected_recovery_pct / 100.0) if op else 0.70

        if stage == ProcessStage.INTAKE:
            return {"feed_rate_t_h": round(wt / 0.5, 1), "power_kw": 30.0, "belt_m_s": 1.2}
        if stage == ProcessStage.XRF_SENSOR:
            return {"scan_s": 2.8, "power_w": 80.0, "accuracy_pct": 99.4}
        if stage == ProcessStage.DECISION_POINT:
            conf = round(batch.decision.confidence * 100.0, 1) if batch.decision else 0.0
            return {"confidence_pct": conf, "latency_ms": 250.0, "threshold_pct": 90.0}
        if stage == ProcessStage.BENEFICIATION:
            return {"throughput_t_h": round(wt / 0.5, 1), "power_kw": 850.0, "p80_um": 75.0}
        if stage == ProcessStage.KILN_ROASTER:
            return {
                "temp_c": roast_temp,
                "na2so4_ratio": na2so4_ratio,
                "power_kw": 5_800.0,   # ~5.8 MW kiln at 950 °C
            }
        if stage == ProcessStage.WATER_LEACH:
            return {"ls_ratio": ls_ratio, "duration_h": 2.0, "temp_c": 75.0}
        if stage == ProcessStage.EVAPORATION:
            lce_rate = round((batch.composition.li_pct / 100.0) * wt * 1000.0 * recovery * 5.323 / 6.0, 1)
            return {"evap_rate_t_h": round(wt / 6.0, 1), "power_kw": 900.0, "crystals_pct": 99.5}
        if stage == ProcessStage.LI_RECOVERY:
            li_kg    = (batch.composition.li_pct / 100.0) * wt * 1_000.0 * recovery
            lce_rate = round(li_kg * 5.323 / 2.0, 1)
            k_kg     = (batch.composition.k_pct / 100.0) * wt * 1_000.0
            k2so4_rate = round(k_kg * 2.231 / 2.0, 1)
            return {"lce_output_kg_h": lce_rate, "k2so4_output_kg_h": k2so4_rate, "purity_pct": 99.5}
        if stage == ProcessStage.TAILINGS:
            return {"tonnage_t": round(self._tailings_tonnage, 1), "belt_m_s": 0.8}
        return {}

    def _idle_params(self, stage: ProcessStage) -> dict[str, float | str]:
        """Default parameters when no batch is at this stage."""
        if stage == ProcessStage.INTAKE:
            return {"feed_rate_t_h": 0.0, "power_kw": 30.0, "belt_m_s": 1.2}
        if stage == ProcessStage.XRF_SENSOR:
            return {"scan_s": 0.0, "power_w": 0.0, "accuracy_pct": 99.4}
        if stage == ProcessStage.DECISION_POINT:
            return {"confidence_pct": 0.0, "latency_ms": 0.0, "threshold_pct": 90.0}
        if stage == ProcessStage.BENEFICIATION:
            return {"throughput_t_h": 0.0, "power_kw": 0.0, "p80_um": 75.0}
        if stage == ProcessStage.KILN_ROASTER:
            return {"temp_c": 0.0, "na2so4_ratio": 0.0, "power_kw": 0.0}
        if stage == ProcessStage.WATER_LEACH:
            return {"ls_ratio": 0.0, "duration_h": 0.0, "temp_c": 0.0}
        if stage == ProcessStage.EVAPORATION:
            return {"evap_rate_t_h": 0.0, "power_kw": 0.0, "crystals_pct": 0.0}
        if stage == ProcessStage.LI_RECOVERY:
            return {"lce_output_kg_h": 0.0, "k2so4_output_kg_h": 0.0, "purity_pct": 99.5}
        if stage == ProcessStage.TAILINGS:
            return {"tonnage_t": round(self._tailings_tonnage, 1), "belt_m_s": 0.8}
        return {}

    # ------------------------------------------------------------------
    # Alerts
    # ------------------------------------------------------------------

    def _add_alert(self, alert_type: AlertType, message: str, batch_id: str | None = None) -> None:
        alert = Alert(type=alert_type, message=message, batch_id=batch_id)
        self.alerts.insert(0, alert)
        if len(self.alerts) > self._max_alerts:
            self.alerts = self.alerts[: self._max_alerts]
