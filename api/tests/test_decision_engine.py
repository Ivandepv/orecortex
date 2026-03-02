"""
Tests for the AI decision engine and economics model.

Reference cases from the Bacadéhuachi, Sonora deposit (Na₂SO₄ roasting route):
  Waste : 30t, Li 0.19%, K 0.82%, Ca 1.8%, HEC → REJECT, loss ~$1,175
  Good  : 28t, Li 0.38%, K 1.82%, Ca 1.2%, POLY → PROCESS, profit ~$3,263
"""

import pytest

from app.models.ore import ClayType, OreComposition
from app.services.decision import analyse_batch
from app.services.economics import calculate_recovery, calculate_revenue


# ---------------------------------------------------------------------------
# Reference cases (Bacadéhuachi showcase batches)
# ---------------------------------------------------------------------------

@pytest.fixture
def waste_composition():
    """HEC Upper Clay, below economic cutoff ~0.24% Li → REJECT."""
    return OreComposition(li_pct=0.19, k_pct=0.82, ca_pct=1.8, clay_type=ClayType.HEC)


@pytest.fixture
def good_composition():
    """POLY Lower Clay, solidly above breakeven → PROCESS."""
    return OreComposition(li_pct=0.38, k_pct=1.82, ca_pct=1.2, clay_type=ClayType.POLY)


def test_waste_case_is_rejected(waste_composition):
    """HEC waste case: 30t, 0.19% Li → REJECT (below economic cutoff ~0.24%)."""
    decision = analyse_batch(waste_composition, weight_tons=30.0)
    assert decision.action.value == "REJECT"
    assert decision.expected_profit_usd < 0


def test_good_case_is_processed(good_composition):
    """POLY good ore: 28t, 0.38% Li → PROCESS with positive profit."""
    decision = analyse_batch(good_composition, weight_tons=28.0)
    assert decision.action.value == "PROCESS"
    assert decision.expected_profit_usd > 0
    assert decision.optimized_params is not None


def test_good_case_economics_ballpark(good_composition):
    """Economics: cost ~$5,208 (28t × $186/t), revenue ~$8,471 (Li₂CO₃ + K₂SO₄)."""
    decision = analyse_batch(good_composition, weight_tons=28.0)
    # Cost: 28 × ($179 + $7) = $5,208
    assert 4_000 < decision.process_cost_usd < 7_000
    # Revenue: Li₂CO₃ + K₂SO₄ credit
    assert 5_000 < decision.expected_revenue_usd < 12_000


def test_waste_case_economics_ballpark(waste_composition):
    """Economics: cost ~$5,580 (30t × $186/t), revenue ~$4,405 → loss."""
    decision = analyse_batch(waste_composition, weight_tons=30.0)
    # Cost: 30 × $186 = $5,580
    assert 4_000 < decision.process_cost_usd < 7_500
    # Revenue below cost (hence rejected)
    assert decision.expected_revenue_usd < decision.process_cost_usd


# ---------------------------------------------------------------------------
# Decision engine properties
# ---------------------------------------------------------------------------

def test_confidence_between_0_and_1(good_composition):
    decision = analyse_batch(good_composition, weight_tons=28.0)
    assert 0.0 <= decision.confidence <= 1.0


def test_reject_has_no_optimized_params(waste_composition):
    decision = analyse_batch(waste_composition, weight_tons=30.0)
    assert decision.optimized_params is None


def test_process_has_optimized_params(good_composition):
    decision = analyse_batch(good_composition, weight_tons=28.0)
    assert decision.optimized_params is not None
    assert decision.optimized_params.roast_temp_celsius > 0
    assert decision.optimized_params.na2so4_ratio > 0
    assert decision.optimized_params.expected_recovery_pct > 0


def test_very_low_grade_is_rejected():
    """Fast-reject path: Li < 0.12% (below Bacadéhuachi reserve cutoff)."""
    low_grade = OreComposition(li_pct=0.05, k_pct=0.25, ca_pct=1.0, clay_type=ClayType.HEC)
    decision = analyse_batch(low_grade, weight_tons=30.0)
    assert decision.action.value == "REJECT"
    assert decision.confidence > 0.95


def test_high_grade_is_processed():
    """Upper Clay at high grade (0.43%) → solidly profitable."""
    high_grade = OreComposition(li_pct=0.43, k_pct=2.1, ca_pct=1.0, clay_type=ClayType.POLY)
    decision = analyse_batch(high_grade, weight_tons=30.0)
    assert decision.action.value == "PROCESS"


# ---------------------------------------------------------------------------
# Recovery model
# ---------------------------------------------------------------------------

def test_poly_recovery_higher_than_hec_at_same_grade():
    """POLY (mica) liberates better in beneficiation than HEC (smectite)."""
    poly = OreComposition(li_pct=0.35, k_pct=1.6, ca_pct=1.5, clay_type=ClayType.POLY)
    hec  = OreComposition(li_pct=0.35, k_pct=1.6, ca_pct=1.5, clay_type=ClayType.HEC)
    assert calculate_recovery(poly) > calculate_recovery(hec)


def test_high_ca_reduces_recovery():
    """High Ca (calcite) penalises Na₂SO₄ roast efficiency."""
    low_ca  = OreComposition(li_pct=0.35, k_pct=1.6, ca_pct=0.5,  clay_type=ClayType.HEC)
    high_ca = OreComposition(li_pct=0.35, k_pct=1.6, ca_pct=3.5,  clay_type=ClayType.HEC)
    assert calculate_recovery(low_ca) > calculate_recovery(high_ca)


def test_recovery_bounded():
    """Recovery must stay within physical bounds [0.40, 0.85]."""
    extreme = OreComposition(li_pct=0.01, k_pct=0.05, ca_pct=15.0, clay_type=ClayType.HEC)
    r = calculate_recovery(extreme)
    assert 0.40 <= r <= 0.85


# ---------------------------------------------------------------------------
# Revenue model
# ---------------------------------------------------------------------------

def test_revenue_scales_with_li_grade():
    """Higher Li grade → more Li₂CO₃ produced → higher revenue."""
    comp_low  = OreComposition(li_pct=0.20, k_pct=0.9, ca_pct=1.5, clay_type=ClayType.HEC)
    comp_high = OreComposition(li_pct=0.40, k_pct=1.8, ca_pct=1.5, clay_type=ClayType.HEC)
    rev_low  = calculate_revenue(comp_low,  30.0, 0.698)
    rev_high = calculate_revenue(comp_high, 30.0, 0.698)
    assert rev_high > rev_low


def test_revenue_scales_with_weight():
    """Larger batch → more Li₂CO₃ + K₂SO₄ → higher total revenue."""
    comp = OreComposition(li_pct=0.35, k_pct=1.6, ca_pct=1.5, clay_type=ClayType.HEC)
    rev_small = calculate_revenue(comp, 20.0, 0.698)
    rev_large = calculate_revenue(comp, 40.0, 0.698)
    assert rev_large > rev_small


def test_k2so4_credit_contributes_to_revenue():
    """Higher K content → larger K₂SO₄ credit → higher revenue even at same Li grade."""
    low_k  = OreComposition(li_pct=0.35, k_pct=0.8, ca_pct=1.0, clay_type=ClayType.HEC)
    high_k = OreComposition(li_pct=0.35, k_pct=2.0, ca_pct=1.0, clay_type=ClayType.HEC)
    rev_low_k  = calculate_revenue(low_k,  30.0, 0.698)
    rev_high_k = calculate_revenue(high_k, 30.0, 0.698)
    assert rev_high_k > rev_low_k
