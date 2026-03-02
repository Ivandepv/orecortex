'use client';

import { useSimulation } from '@/hooks/useSimulation';
import {
  Header,
  ProcessFlowDiagram,
  DecisionPanel,
  AlertsPanel,
  KPIDashboard,
} from '@/components';

export default function HomePage() {
  const {
    isRunning,
    batches,
    equipment,
    kpis,
    alerts,
    currentDecision,
    wsStatus,
    start,
    stop,
    reset,
    setSpeed,
    speed,
  } = useSimulation();

  return (
    <div className="min-h-screen flex flex-col bg-ore-bg">
      <Header
        isRunning={isRunning}
        wsStatus={wsStatus}
        speed={speed}
        onStart={start}
        onStop={stop}
        onReset={reset}
        onSpeedChange={setSpeed}
      />

      <main className="flex-1 p-4 flex flex-col gap-4">
        <section>
          <KPIDashboard kpis={kpis} />
        </section>

        <section className="flex-1 grid grid-cols-12 gap-4">
          <div className="col-span-8 min-h-[420px]">
            <ProcessFlowDiagram batches={batches} equipment={equipment} />
          </div>

          <div className="col-span-4 flex flex-col gap-4">
            <DecisionPanel batch={currentDecision} />
            <AlertsPanel alerts={alerts} />
          </div>
        </section>

        <footer className="text-center text-xs text-ore-dim py-1">
          Based on Tesla Patent US 2021/0207243 A1 — Selective Extraction of Lithium from Clay Minerals
        </footer>
      </main>
    </div>
  );
}
