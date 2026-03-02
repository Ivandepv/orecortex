"""Tests for the simulation engine and session."""

import pytest

from app.models.ore import BatchStatus, ClayType, OreComposition, ProcessStage
from app.services.simulation import SimulationSession, generate_ore_batch


def test_generate_batch_has_valid_composition():
    batch = generate_ore_batch(truck_number=1)
    assert 0 < batch.composition.li_pct < 5.0
    assert batch.composition.k_pct > 0
    assert batch.weight_tons > 0
    assert batch.truck_number == 1


def test_generate_batch_random_truck_number():
    b1 = generate_ore_batch()
    b2 = generate_ore_batch()
    assert b2.truck_number == b1.truck_number + 1


def test_session_spawn_batch():
    session = SimulationSession()
    batch = session.spawn_batch()
    assert batch.truck_number == 1
    assert len(session.batches) == 1
    assert len(session.alerts) == 1


def test_session_advance_through_pipeline():
    session = SimulationSession()
    batch = session.spawn_batch()

    # INTAKE → XRF_SENSOR
    batch = session.advance_batch(batch)
    assert batch.position == ProcessStage.XRF_SENSOR

    # XRF_SENSOR → DECISION_POINT
    batch = session.advance_batch(batch)
    assert batch.position == ProcessStage.DECISION_POINT

    # DECISION_POINT (1st visit): analyse — batch stays here with decision set
    batch = session.advance_batch(batch)
    assert batch.position == ProcessStage.DECISION_POINT
    assert batch.decision is not None

    # DECISION_POINT (2nd visit): route — batch moves to BENEFICIATION or TAILINGS
    batch = session.advance_batch(batch)
    assert batch.position in (ProcessStage.BENEFICIATION, ProcessStage.TAILINGS)


def test_session_kpis_update_on_reject():
    session = SimulationSession()
    # Force a very low-grade batch that will be rejected (fast-reject path)
    from app.models.ore import OreBatch
    low_grade = OreComposition(li_pct=0.05, k_pct=0.25, ca_pct=1.0, clay_type=ClayType.HEC)
    batch = OreBatch(truck_number=1, weight_tons=30.0, composition=low_grade)
    session.batches.append(batch)

    # Advance to decision point
    session.advance_batch(batch)  # INTAKE → XRF
    b = session.batches[0]
    session.advance_batch(b)      # XRF → DECISION_POINT
    b = session.batches[0]
    session.advance_batch(b)      # DECISION_POINT (1st visit): sets decision, stays
    b = session.batches[0]
    session.advance_batch(b)      # DECISION_POINT (2nd visit): routes to TAILINGS

    assert session.kpis.batches_rejected == 1
    assert session.kpis.total_savings_usd > 0


def test_session_reset_clears_state():
    session = SimulationSession()
    session.spawn_batch()
    session.spawn_batch()
    session.reset()

    assert len(session.batches) == 0
    assert len(session.alerts) == 0
    assert session.kpis.batches_processed == 0
    assert session.kpis.batches_rejected == 0
    assert session._truck_counter == 0


def test_session_alerts_capped():
    session = SimulationSession()
    for _ in range(30):
        session.spawn_batch()
    assert len(session.alerts) <= session._max_alerts
