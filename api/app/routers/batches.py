"""
REST API routes for ore batch operations.

POST /batches/generate   – Generate a random ore batch (no analysis)
POST /batches/analyze    – Analyze composition and return PROCESS/REJECT decision
POST /batches/simulate   – Run full simulate_processing on an already-decided batch
"""

from fastapi import APIRouter
from pydantic import BaseModel

from app.models.ore import AnalyzeRequest, BatchDecision, OreBatch, ProcessingResults
from app.services.decision import analyse_batch
from app.services.simulation import generate_ore_batch, simulate_processing_result

router = APIRouter(prefix="/batches", tags=["batches"])


# ---------------------------------------------------------------------------
# Generate
# ---------------------------------------------------------------------------

class GenerateRequest(BaseModel):
    truck_number: int | None = None


@router.post("/generate", response_model=OreBatch, summary="Generate a random ore batch")
def generate_batch(body: GenerateRequest = GenerateRequest()) -> OreBatch:
    """
    Generate a random ore batch sampled from Bacadéhuachi deposit distributions.
    No AI analysis is performed; use /analyze for that.
    """
    return generate_ore_batch(truck_number=body.truck_number)


# ---------------------------------------------------------------------------
# Analyze
# ---------------------------------------------------------------------------

@router.post("/analyze", response_model=BatchDecision, summary="Analyze ore batch → PROCESS/REJECT")
def analyze_batch(body: AnalyzeRequest) -> BatchDecision:
    """
    Run the AI economic decision engine on the supplied ore composition.

    Returns a full BatchDecision with:
    - PROCESS or REJECT action
    - Confidence score (0–1)
    - Process cost, expected revenue, expected profit
    - Optimized parameters (NaCl/MgCl₂, mill time, leach temp) – only when PROCESS
    - Human-readable reasoning
    """
    return analyse_batch(body.composition, body.weight_tons)


# ---------------------------------------------------------------------------
# Generate + Analyze (convenience endpoint)
# ---------------------------------------------------------------------------

class GenerateAndAnalyzeResponse(BaseModel):
    batch: OreBatch
    decision: BatchDecision


@router.post(
    "/generate-and-analyze",
    response_model=GenerateAndAnalyzeResponse,
    summary="Generate a random batch and immediately analyze it",
)
def generate_and_analyze(body: GenerateRequest = GenerateRequest()) -> GenerateAndAnalyzeResponse:
    """
    Convenience endpoint that generates a random batch AND runs the decision engine.
    Useful for rapid demos and frontend polling.
    """
    batch = generate_ore_batch(truck_number=body.truck_number)
    decision = analyse_batch(batch.composition, batch.weight_tons)
    batch = batch.model_copy(update={"decision": decision})
    return GenerateAndAnalyzeResponse(batch=batch, decision=decision)


# ---------------------------------------------------------------------------
# Simulate processing
# ---------------------------------------------------------------------------

@router.post(
    "/simulate-processing",
    response_model=ProcessingResults,
    summary="Simulate actual processing results for an approved batch",
)
def simulate_processing(batch: OreBatch) -> ProcessingResults:
    """
    Given a batch that already has a PROCESS decision attached, simulate the
    actual plant processing results (recovery, Li output, profit).

    Apply ±8% variance on recovery to model real plant behaviour.
    """
    return simulate_processing_result(batch)
