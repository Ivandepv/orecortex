"""
Pytest configuration for OreCortex API tests.

Trains the AI engine once per session before any tests run.
In production this is handled by the FastAPI lifespan hook.
"""

import pytest


@pytest.fixture(scope="session", autouse=True)
def train_ai_engine():
    """Train the AIEngine singleton before any tests that need it."""
    from app.services.ai_engine import ai_engine
    if not ai_engine._trained:
        ai_engine.train(n_samples=2_000)  # small sample for test speed
