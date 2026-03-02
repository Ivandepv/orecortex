# OreCortex MVP — Lithium Clay Extraction Simulator

> AI-powered mineral processing optimization platform. Real-time simulation of the Na₂SO₄ sulfation roasting process for lithium extraction from clay minerals, modeled on the Sonora (Bacadéhuachi) lithium clay deposit.

---

## Overview

OreCortex MVP demonstrates the core value proposition: **See → Think → Act in 3 seconds**.

The simulator models how an AI system analyzes incoming ore trucks at a clay lithium processing plant, makes economic process/reject decisions, and optimizes roasting parameters — all in real time. Every batch is evaluated using a two-phase machine learning pipeline before entering the kiln.

**Use case:** Lithium clay extraction via Na₂SO₄ sulfation roasting, based on the Bacadéhuachi (Sonora, Mexico) deposit — one of the world's largest lithium clay resources at ~8.8 Mt LCE, operated under the Ganfeng Lithium feasibility study (2018).

---

## Process: Na₂SO₄ Sulfation Roasting

This simulation implements the **sodium sulfate (Na₂SO₄) roasting route** — not acid leaching. The Sonora project specifically abandoned H₂SO₄ leaching in favor of this approach due to the refractory nature of polylithionite (mica-hosted lithium).

**Process stages simulated:**

| # | Stage | Description |
|---|-------|-------------|
| 1 | Intake | Truck arrives with ore batch |
| 2 | XRF Sensor | Automated elemental scan (Li, K, Ca, Al, Si, Fe, moisture) |
| 3 | Decision Point | AI + economics analysis: PROCESS or REJECT |
| 4 | Beneficiation | Screening, attrition scrubbing, hydrocyclone classification, calcite flotation |
| 5 | Kiln Roaster | Na₂SO₄ sulfation roasting at ~920–980°C for 1 hour |
| 6 | Water Leach | Water leaching of calcine to dissolve Li₂SO₄ |
| 7 | Evaporation | Multi-effect evaporation to concentrate Li solution |
| 8 | Li Recovery | Li₂CO₃ crystallization + K₂SO₄ co-product recovery |
| 9 | Tailings | Tailings disposal / circuit return |

**Resource consumption per ton of ore:**
- Energy: ~730 kWh/t (kiln-dominant: 580 kWh/t)
- Water: ~3.7 m³/t (leach-dominant: 3.0 m³/t)

---

## Ore Model — Bacadéhuachi Deposit

Three clay unit types are simulated based on the actual deposit geology:

| Type | Unit | Li Grade | Li Recovery | Fraction |
|------|------|----------|-------------|----------|
| **POLY** (Polylithionite) | Lower Clay | 0.25–0.43 wt% | 72% | 35% |
| **HEC** (Hectorite) | Upper Clay | 0.19–0.28 wt% | 69.8% | 45% |
| **MIXED** (Transitional) | Transition | 0.22–0.38 wt% | 70.5% | 20% |

Recovery penalties are applied dynamically:
- **Calcite (Ca > 2.5%):** −0.8% recovery per 1% excess (competes with Li₂SO₄ formation)
- **High moisture (> 18%):** −0.4% recovery per 1% excess (kiln pre-drying inefficiency)
- **High silica (Si > 32%):** −0.3% recovery per 1% excess (poor mineral liberation)

---

## AI Decision Engine — Two-Phase ML

### Phase 1: Process/Reject Decision

Every batch at the Decision Point is evaluated by two parallel systems:

1. **Economics model** — always runs:
   - Revenue = Li₂CO₃ output × $20,000/t + K₂SO₄ credit × $280/t
   - Cost = (processing $179/t + mining $7/t) × batch weight
   - Rule: PROCESS if `revenue − cost > 0`

2. **AI Classifier** (scikit-learn `GradientBoostingClassifier`):
   - Trained on 10,000 synthetic samples from the economics model
   - 8 features: Li%, K%, Ca%, K/Li ratio, Ca/Li ratio, weight, clay type, moisture
   - Threshold: if AI confidence ≥ 90%, AI overrides economics; otherwise economics wins

### Phase 2: Parameter Optimization (Advisory)

Runs only when Phase 1 decision = PROCESS. Four `GradientBoostingRegressor` models predict optimal operating parameters:

| Target | Range | Key Drivers |
|--------|-------|-------------|
| Na₂SO₄ dose ratio | 0.25–0.45 kg/kg ore | Calcite content (Ca > 2.0%) |
| Beneficiation mill time | 1.5–4.0 h | Silica hardness (Si > 28%) |
| Roast temperature | 920–980°C | Clay type + Ca penalty |
| Expected Li recovery | 40–85% | All mineralogical variables |

The optimizer flags the primary metallurgical driver: `HIGH_CALCIUM`, `SILICA_HARDNESS`, `HIGH_MOISTURE`, or `OPTIMAL`, and calculates whether the ML-adjusted parameters improve profit by ≥ $20 vs. baseline.

---

## Economics Reference

| Parameter | Value |
|-----------|-------|
| Li₂CO₃ price | $20,000 / t LCE |
| LCE conversion | 5.323 kg Li₂CO₃ per kg Li |
| K₂SO₄ price | $280 / t SOP |
| K₂SO₄ conversion | 2.231 kg K₂SO₄ per kg K |
| Processing cost | $179 / t ore |
| Mining cost | $7 / t ore |
| Minimum Li cutoff | 0.12 wt% (fast-reject) |

---

## KPIs Tracked

| KPI | Description |
|-----|-------------|
| Avoided Losses | Money saved by correctly rejecting unprofitable batches |
| Total Profit | Cumulative profit from all completed batches |
| Avg Li Recovery | Rolling average extraction efficiency (%) |
| Reject Rate | Percentage of batches rejected as uneconomic |
| Batches Processed | Count of completed process runs |
| Batches Rejected | Count of economically rejected trucks |
| Energy Used | Total kWh consumed across all active stages |
| Water Used | Total m³ used across all active stages |

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│               FRONTEND  (Next.js 14 + React 18)         │
│  page.tsx → Header, KPIDashboard, ProcessFlowDiagram    │
│  useSimulation hook ←──── WebSocket ─────────────────── │
└──────────────────────────────┬──────────────────────────┘
                               │ SimulationState (JSON)
┌──────────────────────────────▼──────────────────────────┐
│               BACKEND  (FastAPI + Python 3.13)           │
│  /ws/simulation      — WebSocket real-time engine       │
│  /api/v1/batches     — REST: generate, analyze, simulate│
├─────────────────────────────────────────────────────────┤
│  ai_engine.py        — Phase 1 GBM classifier           │
│  process_optimizer.py— Phase 2 (4× GBM regressors)     │
│  economics.py        — Revenue/cost/profit model        │
│  decision.py         — Two-phase decision pipeline      │
│  sensor_simulator.py — XRF noise + calibration model    │
└─────────────────────────────────────────────────────────┘
```

**Data flow:**
1. WebSocket client connects → backend creates in-memory `SimulationSession`
2. `start` command → batches spawn every 8 s (adjustable 0.5×–5× speed)
3. Each batch advances one stage every 2 s
4. At XRF stage → simulated elemental scan with realistic noise
5. At Decision Point → Phase 1 + Phase 2 ML pipeline runs
6. At Li Recovery → actual recovery calculated (±8% plant variance)
7. KPIs updated → full state broadcast to client

---

## Project Structure

```
orecortex-mvp/
├── src/
│   ├── app/
│   │   ├── layout.tsx            # Root layout
│   │   ├── page.tsx              # Main page (orchestrates all components)
│   │   └── globals.css           # Design system / CSS variables
│   ├── components/
│   │   ├── ui/
│   │   │   ├── Header.tsx        # Controls: start/stop/reset + speed slider
│   │   │   ├── KPICard.tsx       # Reusable KPI card
│   │   │   ├── AlertsPanel.tsx   # Live event log
│   │   │   ├── DecisionPanel.tsx # AI decision visualization
│   │   │   └── ThemeToggle.tsx   # Light/dark mode
│   │   ├── process/
│   │   │   └── ProcessFlowDiagram.tsx  # SVG P&ID pipeline (9 stages)
│   │   └── dashboard/
│   │       └── KPIDashboard.tsx  # 8-card KPI grid
│   ├── hooks/
│   │   ├── useSimulation.ts      # WebSocket state management + auto-reconnect
│   │   └── useTheme.ts           # Dark/light theme hook
│   ├── lib/
│   │   ├── simulation-engine.ts  # Client-side simulation utilities
│   │   └── utils.ts              # Helper functions (cn, formatters)
│   └── types/
│       └── index.ts              # All TypeScript type definitions
├── api/
│   ├── main.py                   # FastAPI entry + ML model training at startup
│   ├── app/
│   │   ├── config.py             # Economics constants + timing parameters
│   │   ├── models/ore.py         # Pydantic models (mirrors TypeScript types)
│   │   ├── routers/
│   │   │   ├── batches.py        # REST endpoints
│   │   │   └── simulation_ws.py  # WebSocket session handler
│   │   └── services/
│   │       ├── ai_engine.py      # Phase 1: GBM classifier
│   │       ├── process_optimizer.py # Phase 2: 4× GBM regressors
│   │       ├── decision.py       # Two-phase decision pipeline
│   │       ├── economics.py      # Revenue/cost/profit calculations
│   │       └── sensor_simulator.py  # XRF scan simulation
├── docs/
│   └── sonora-research.md        # Full Bacadéhuachi deposit research dossier
├── package.json
├── tailwind.config.ts
└── tsconfig.json
```

---

## Getting Started

### Prerequisites

- Node.js 18+ (frontend)
- Python 3.11+ (backend)
- `bun` or `npm`

### Frontend

```bash
# Install dependencies
npm install

# Start development server
npm run dev
# → http://localhost:3000
```

### Backend

```bash
cd api

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt   # or: pip install fastapi uvicorn scikit-learn numpy pydantic-settings

# Start API server (trains ML models on startup, ~2s)
uvicorn main:app --reload --port 8000
# → http://localhost:8000/docs   (Swagger UI)
# → http://localhost:8000/redoc  (ReDoc)
```

Both servers must be running simultaneously. The frontend connects to the backend via WebSocket at `ws://localhost:8000/ws/simulation`.

---

## How to Use

1. Open `http://localhost:3000`
2. Click **Start** — ore trucks begin arriving every 8 seconds
3. Watch batches move through the P&ID diagram in real time
4. At the **Decision Point**, see the AI confidence score and economics breakdown
5. When decision = PROCESS, the Phase 2 optimizer recommends Na₂SO₄ dose, mill time, and roast temperature
6. Track KPIs accumulating in the dashboard
7. Use the speed slider (0.5×–5×) to accelerate simulation
8. Click **Reset** to clear all batches and restart KPIs

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend framework | Next.js 14 (App Router) |
| UI library | React 18 |
| Language | TypeScript 5.3 |
| Styling | Tailwind CSS 3.4 |
| Icons | Lucide React |
| Backend framework | FastAPI |
| ML models | scikit-learn (GradientBoosting ×5) |
| Data validation | Pydantic v2 |
| Runtime | Python 3.13 |
| Real-time | WebSocket (native FastAPI) |
| State management | Custom React hook (no Redux) |

---

## Design System

| Token | Color | Usage |
|-------|-------|-------|
| Primary | Sky blue `#0ea5e9` | Controls, active states |
| Success | Emerald `#22c55e` | PROCESS decisions, profits |
| Warning | Amber `#f59e0b` | Borderline cases, alerts |
| Danger | Red `#ef4444` | REJECT decisions, losses |
| Surface | Slate dark `#0f172a` | Background |

---

## Geological Reference

The simulation is calibrated to the **Bacadéhuachi (Sonora) lithium clay deposit**:

- **Location:** Bacadéhuachi, Sonora, Mexico
- **Owner:** Ganfeng Lithium (100%)
- **Total resource:** ~8.8 Mt LCE (Measured + Indicated + Inferred)
- **Mineral reserve (FS 2018):** 243.8 Mt ore at 3,480 ppm Li (4.52 Mt LCE P+P)
- **Primary Li mineral:** Polylithionite (Lower Clay) + Hectorite (Upper Clay)
- **Processing route:** Na₂SO₄ sulfation roasting at ~950°C + water leaching
- **Overall recovery (FS):** 69.8%
- **Projected OPEX:** US$3,910/t LCE
- **Status:** Halted — Mexico lithium nationalization (April 2022); all concessions cancelled August 2023; ICSID arbitration (Case ARB/24/21) ongoing

> Full quantitative data in [`docs/sonora-research.md`](docs/sonora-research.md)

---

## License

Proprietary — OreCortex © 2025

For investment inquiries or partnership opportunities, contact the OreCortex team.

---

*OreCortex — Transforming mining from reactive to predictive*
