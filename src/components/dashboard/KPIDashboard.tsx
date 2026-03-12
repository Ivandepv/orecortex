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
import { useLanguage } from '@/context/LanguageContext';

interface KPIDashboardProps {
  kpis: PlantKPIs;
}

export function KPIDashboard({ kpis }: KPIDashboardProps) {
  const { t } = useLanguage();

  const energyMwh = kpis.energy_used_kwh / 1000;
  const energyLabel = energyMwh >= 1
    ? `${energyMwh.toFixed(2)} MWh`
    : `${kpis.energy_used_kwh.toFixed(0)} kWh`;

  return (
    <div className="grid grid-cols-4 xl:grid-cols-8 gap-3">
      <KPICard
        title={t('avoidedLosses')}
        value={formatCurrency(kpis.total_savings_usd)}
        icon={<DollarSign className="w-4 h-4" />}
        color="success"
        trend={kpis.total_savings_usd > 0 ? 'up' : 'neutral'}
        size="sm"
      />

      <KPICard
        title={t('totalProfit')}
        value={formatCurrency(kpis.total_profit_usd)}
        icon={<TrendingUp className="w-4 h-4" />}
        color="brand"
        trend={kpis.total_profit_usd > 0 ? 'up' : 'neutral'}
        size="sm"
      />

      <KPICard
        title={t('avgLiRecovery')}
        value={`${kpis.avg_recovery_pct.toFixed(1)}%`}
        icon={<Percent className="w-4 h-4" />}
        color="brand"
        trend={kpis.avg_recovery_pct > 55 ? 'up' : 'neutral'}
        size="sm"
      />

      <KPICard
        title={t('rejectRate')}
        value={`${kpis.reject_rate_pct.toFixed(0)}%`}
        unit={`${kpis.batches_rejected} ${t('batches')}`}
        icon={<Cpu className="w-4 h-4" />}
        color="warning"
        size="sm"
      />

      <KPICard
        title={t('processed')}
        value={kpis.batches_processed}
        unit={t('batches')}
        icon={<CheckCircle2 className="w-4 h-4" />}
        color="success"
        size="sm"
      />

      <KPICard
        title={t('rejected')}
        value={kpis.batches_rejected}
        unit={`${t('of')} ${kpis.total_batches}`}
        icon={<XCircle className="w-4 h-4" />}
        color="danger"
        size="sm"
      />

      <KPICard
        title={t('energyUsed')}
        value={energyLabel}
        icon={<Zap className="w-4 h-4" />}
        color="warning"
        trend={kpis.energy_used_kwh > 0 ? 'up' : 'neutral'}
        size="sm"
      />

      <KPICard
        title={t('waterUsed')}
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
