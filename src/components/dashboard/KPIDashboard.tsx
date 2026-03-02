'use client';

import { KPICard } from '@/components/ui/KPICard';
import {
  DollarSign,
  TrendingUp,
  Percent,
  CheckCircle2,
  XCircle,
  Cpu,
  Zap,
  Droplets,
} from 'lucide-react';
import type { PlantKPIs } from '@/types';
import { formatCurrency } from '@/lib/utils';

interface KPIDashboardProps {
  kpis: PlantKPIs;
}

export function KPIDashboard({ kpis }: KPIDashboardProps) {
  const energyMwh = kpis.energy_used_kwh / 1000;
  const energyLabel = energyMwh >= 1
    ? `${energyMwh.toFixed(2)} MWh`
    : `${kpis.energy_used_kwh.toFixed(0)} kWh`;

  return (
    <div className="grid grid-cols-4 xl:grid-cols-8 gap-3">
      {/* Avoided Losses */}
      <KPICard
        title="Avoided Losses"
        value={formatCurrency(kpis.total_savings_usd)}
        icon={<DollarSign className="w-4 h-4" />}
        color="success"
        trend={kpis.total_savings_usd > 0 ? 'up' : 'neutral'}
        size="sm"
      />

      {/* Total Profit */}
      <KPICard
        title="Total Profit"
        value={formatCurrency(kpis.total_profit_usd)}
        icon={<TrendingUp className="w-4 h-4" />}
        color="brand"
        trend={kpis.total_profit_usd > 0 ? 'up' : 'neutral'}
        size="sm"
      />

      {/* Avg Li Recovery */}
      <KPICard
        title="Avg Li Recovery"
        value={`${kpis.avg_recovery_pct.toFixed(1)}%`}
        icon={<Percent className="w-4 h-4" />}
        color="brand"
        trend={kpis.avg_recovery_pct > 55 ? 'up' : 'neutral'}
        size="sm"
      />

      {/* Reject Rate */}
      <KPICard
        title="Reject Rate"
        value={`${kpis.reject_rate_pct.toFixed(0)}%`}
        unit={`${kpis.batches_rejected} batches`}
        icon={<Cpu className="w-4 h-4" />}
        color="warning"
        size="sm"
      />

      {/* Batches Processed */}
      <KPICard
        title="Processed"
        value={kpis.batches_processed}
        unit="batches"
        icon={<CheckCircle2 className="w-4 h-4" />}
        color="success"
        size="sm"
      />

      {/* Batches Rejected */}
      <KPICard
        title="Rejected"
        value={kpis.batches_rejected}
        unit={`of ${kpis.total_batches}`}
        icon={<XCircle className="w-4 h-4" />}
        color="danger"
        size="sm"
      />

      {/* Energy Used */}
      <KPICard
        title="Energy Used"
        value={energyLabel}
        icon={<Zap className="w-4 h-4" />}
        color="warning"
        trend={kpis.energy_used_kwh > 0 ? 'up' : 'neutral'}
        size="sm"
      />

      {/* Water Used */}
      <KPICard
        title="Water Used"
        value={`${kpis.water_used_m3.toFixed(1)}`}
        unit="m³"
        icon={<Droplets className="w-4 h-4" />}
        color="brand"
        trend={kpis.water_used_m3 > 0 ? 'up' : 'neutral'}
        size="sm"
      />
    </div>
  );
}
