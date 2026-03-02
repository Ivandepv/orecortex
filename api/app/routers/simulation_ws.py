"""
WebSocket endpoint for real-time simulation streaming.

The client connects to WS /ws/simulation and receives JSON state snapshots
after every event.  It can send control messages to start/stop/set speed/reset.

Message protocol (client → server):
  {"action": "start"}
  {"action": "stop"}
  {"action": "reset"}
  {"action": "set_speed", "speed": 2.0}
  {"action": "tick"}          ← manual advance (useful for testing)

Message protocol (server → client):
  Full SimulationState JSON snapshot after each state change.
"""

from __future__ import annotations

import asyncio
import json
import logging

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.models.ore import BatchStatus, SimulationState
from app.services.simulation import SimulationSession

logger = logging.getLogger(__name__)
router = APIRouter(tags=["simulation"])

# Timing constants (seconds, divided by speed multiplier)
_STAGE_ADVANCE_INTERVAL = 2.0   # how often batches advance one stage
_BATCH_SPAWN_INTERVAL = 8.0     # how often a new truck arrives


@router.websocket("/ws/simulation")
async def simulation_websocket(websocket: WebSocket) -> None:
    await websocket.accept()
    session = SimulationSession()
    logger.info("WebSocket simulation session started")

    spawn_task: asyncio.Task | None = None
    advance_task: asyncio.Task | None = None

    async def send_state() -> None:
        state = SimulationState(
            batches=session.batches[-20:],   # cap payload size
            equipment=session.equipment,
            kpis=session.kpis,
            alerts=session.alerts[:10],
            is_running=session.is_running,
            speed=session.speed,
        )
        await websocket.send_text(state.model_dump_json())

    async def advance_loop() -> None:
        while session.is_running:
            interval = _STAGE_ADVANCE_INTERVAL / session.speed
            await asyncio.sleep(interval)
            if not session.is_running:
                break
            # Advance all in-flight batches one step
            in_flight = [
                b for b in session.batches
                if b.status not in (BatchStatus.COMPLETED, BatchStatus.REJECTED)
            ]
            for batch in in_flight:
                session.advance_batch(batch)
            await send_state()

    async def spawn_loop() -> None:
        while session.is_running:
            interval = _BATCH_SPAWN_INTERVAL / session.speed
            await asyncio.sleep(interval)
            if not session.is_running:
                break
            session.spawn_batch()
            await send_state()

    try:
        # Send initial state immediately
        await send_state()

        while True:
            raw = await websocket.receive_text()
            try:
                msg = json.loads(raw)
            except json.JSONDecodeError:
                continue

            action = msg.get("action", "")

            if action == "start" and not session.is_running:
                session.is_running = True
                # Spawn the first batch immediately on start
                session.spawn_batch()
                advance_task = asyncio.create_task(advance_loop())
                spawn_task = asyncio.create_task(spawn_loop())
                await send_state()

            elif action == "stop" and session.is_running:
                session.is_running = False
                if advance_task:
                    advance_task.cancel()
                if spawn_task:
                    spawn_task.cancel()
                await send_state()

            elif action == "reset":
                session.is_running = False
                if advance_task:
                    advance_task.cancel()
                if spawn_task:
                    spawn_task.cancel()
                session.reset()
                await send_state()

            elif action == "set_speed":
                new_speed = float(msg.get("speed", 1.0))
                session.speed = max(0.5, min(5.0, new_speed))
                await send_state()

            elif action == "tick":
                # Manual single-step advance (for testing / slow-mode demos)
                in_flight = [
                    b for b in session.batches
                    if b.status not in (BatchStatus.COMPLETED, BatchStatus.REJECTED)
                ]
                for batch in in_flight:
                    session.advance_batch(batch)
                await send_state()

    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected")
        session.is_running = False
        if advance_task:
            advance_task.cancel()
        if spawn_task:
            spawn_task.cancel()
