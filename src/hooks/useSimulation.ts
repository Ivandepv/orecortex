'use client';

import { useCallback, useEffect, useRef, useState } from 'react';
import type { OreBatch, Equipment, PlantKPIs, Alert, SimulationState } from '@/types';

const WS_URL =
  typeof window !== 'undefined'
    ? (process.env.NEXT_PUBLIC_WS_URL ?? 'ws://localhost:8000/ws/simulation')
    : 'ws://localhost:8000/ws/simulation';

const INITIAL_KPIS: PlantKPIs = {
  total_savings_usd: 0,
  total_profit_usd: 0,
  batches_processed: 0,
  batches_rejected: 0,
  avg_recovery_pct: 0,
  throughput_t_per_h: 0,
  energy_used_kwh: 0,
  water_used_m3: 0,
  reject_rate_pct: 0,
  total_batches: 0,
};

export type WsStatus = 'connecting' | 'connected' | 'disconnected' | 'error';

export interface UseSimulationReturn {
  isRunning: boolean;
  batches: OreBatch[];
  equipment: Equipment[];
  kpis: PlantKPIs;
  alerts: Alert[];
  currentDecision: OreBatch | null;
  wsStatus: WsStatus;
  speed: number;
  start: () => void;
  stop: () => void;
  reset: () => void;
  setSpeed: (speed: number) => void;
}

export function useSimulation(): UseSimulationReturn {
  const [batches, setBatches] = useState<OreBatch[]>([]);
  const [equipment, setEquipment] = useState<Equipment[]>([]);
  const [kpis, setKpis] = useState<PlantKPIs>(INITIAL_KPIS);
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [isRunning, setIsRunning] = useState(false);
  const [speed, setSpeedState] = useState(1.0);
  const [wsStatus, setWsStatus] = useState<WsStatus>('disconnected');

  const wsRef = useRef<WebSocket | null>(null);

  const send = useCallback((msg: object) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(msg));
    }
  }, []);

  useEffect(() => {
    let reconnectTimeout: ReturnType<typeof setTimeout> | null = null;
    let unmounted = false;

    function connect() {
      if (unmounted) return;
      setWsStatus('connecting');

      const ws = new WebSocket(WS_URL);
      wsRef.current = ws;

      ws.onopen = () => {
        if (unmounted) return;
        setWsStatus('connected');
        if (reconnectTimeout) {
          clearTimeout(reconnectTimeout);
          reconnectTimeout = null;
        }
      };

      ws.onmessage = (event: MessageEvent) => {
        if (unmounted) return;
        try {
          const state: SimulationState = JSON.parse(event.data as string);
          setBatches(state.batches);
          setEquipment(state.equipment);
          setKpis(state.kpis);
          setAlerts(state.alerts);
          setIsRunning(state.is_running);
          setSpeedState(state.speed);
        } catch (err) {
          console.error('[OreCortex] Failed to parse simulation state', err);
        }
      };

      ws.onerror = () => {
        if (!unmounted) setWsStatus('error');
      };

      ws.onclose = () => {
        if (unmounted) return;
        setWsStatus('disconnected');
        // Retry after 3 s
        reconnectTimeout = setTimeout(connect, 3_000);
      };
    }

    connect();

    return () => {
      unmounted = true;
      if (reconnectTimeout) clearTimeout(reconnectTimeout);
      wsRef.current?.close();
      wsRef.current = null;
    };
  }, []); // run once on mount

  const start = useCallback(() => send({ action: 'start' }), [send]);
  const stop = useCallback(() => send({ action: 'stop' }), [send]);
  const reset = useCallback(() => send({ action: 'reset' }), [send]);
  const setSpeed = useCallback((s: number) => send({ action: 'set_speed', speed: s }), [send]);

  // Derive current decision: the batch sitting at DECISION_POINT
  const currentDecision: OreBatch | null =
    batches.find((b) => b.position === 'DECISION_POINT') ?? null;

  return {
    isRunning,
    batches,
    equipment,
    kpis,
    alerts,
    currentDecision,
    wsStatus,
    speed,
    start,
    stop,
    reset,
    setSpeed,
  };
}
