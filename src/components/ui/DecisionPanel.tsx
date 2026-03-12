'use client';

import { cn } from '@/lib/utils';
import {
  Brain, Check, X, DollarSign, Percent, Cpu, Zap,
  Sparkles, AlertTriangle, TrendingUp, TrendingDown, Flame,
} from 'lucide-react';
import type { OptimizerRecommendation, OreBatch } from '@/types';
import { useLanguage } from '@/context/LanguageContext';

interface DecisionPanelProps {
  batch: OreBatch | null;
}

// Abbreviations are the same in both languages
const clayLabels: Record<string, string> = {
  POLY:  'POLY',
  HEC:   'HEC',
  MIXED: 'MIX',
};

const driverColors: Record<string, string> = {
  HIGH_CALCIUM:    'text-amber-400 bg-amber-500/20 border-amber-500/30',
  SILICA_HARDNESS: 'text-sky-400   bg-sky-500/20   border-sky-500/30',
  HIGH_MOISTURE:   'text-blue-400  bg-blue-500/20  border-blue-500/30',
  OPTIMAL:         'text-emerald-400 bg-emerald-500/20 border-emerald-500/30',
};

function OptimizerSection({ opt }: { opt: OptimizerRecommendation }) {
  const { t } = useLanguage();
  const deltaPositive  = opt.recovery_delta_pct >= 0;
  const profitPositive = opt.updated_profit_usd  >= 0;

  const driverLabels: Record<string, string> = {
    HIGH_CALCIUM:    t('highCa'),
    SILICA_HARDNESS: t('highSi'),
    HIGH_MOISTURE:   t('highMoisture'),
    OPTIMAL:         t('optimal'),
  };

  if (!opt.is_optimizable) {
    return (
      <div className="flex items-center gap-2 px-3 py-2 rounded-lg bg-ore-elevated border border-ore-border/40">
        <Check className="w-4 h-4 text-emerald-400 flex-shrink-0" />
        <span className="text-xs text-ore-muted flex-1">{t('optimizerRanOptimal')}</span>
        <span className="text-xs font-mono text-ore-dim">
          Δ {deltaPositive ? '+' : ''}{opt.recovery_delta_pct.toFixed(1)}% rec
        </span>
        <span className={cn('text-xs font-bold px-1.5 py-0.5 rounded border', driverColors[opt.primary_driver] ?? driverColors.OPTIMAL)}>
          {driverLabels[opt.primary_driver] ?? opt.primary_driver}
        </span>
      </div>
    );
  }

  return (
    <div className="space-y-2">
      {/* Banner */}
      <div
        className={cn(
          'flex items-center gap-2 px-3 py-2 rounded-lg border',
          opt.is_optimizable
            ? 'bg-emerald-500/10 border-emerald-500/30'
            : 'bg-ore-elevated border-ore-border/40'
        )}
      >
        <Sparkles className={cn('w-4 h-4 flex-shrink-0', opt.is_optimizable ? 'text-emerald-400' : 'text-ore-muted')} />
        <span className={cn('text-xs font-bold uppercase tracking-wider flex-1', opt.is_optimizable ? 'text-emerald-500' : 'text-ore-muted')}>
          {opt.is_optimizable ? t('optimizationRecommended') : t('noOptimizationRec')}
        </span>
        {opt.is_optimizable && (
          <span className="text-xs font-mono font-bold text-emerald-400">
            +${opt.profit_improvement_usd.toFixed(0)}
          </span>
        )}
      </div>

      {/* Recovery comparison */}
      <div className="grid grid-cols-2 gap-2 px-1">
        <div className="p-2 rounded-lg bg-ore-elevated border border-ore-border/30">
          <div className="text-xs text-ore-dim mb-0.5">{t('baselineRecovery')}</div>
          <div className="text-sm font-mono font-semibold text-ore-text">
            {opt.baseline_recovery_pct.toFixed(1)}%
          </div>
        </div>
        <div className={cn('p-2 rounded-lg border', deltaPositive ? 'bg-emerald-500/10 border-emerald-500/25' : 'bg-red-500/10 border-red-500/25')}>
          <div className="text-xs text-ore-dim mb-0.5">{t('mlPredicted')}</div>
          <div className="flex items-center gap-1.5">
            <span className="text-sm font-mono font-semibold text-ore-text">
              {opt.predicted_recovery_pct.toFixed(1)}%
            </span>
            <span className={cn('flex items-center gap-0.5 text-xs px-1 py-0.5 rounded font-semibold', deltaPositive ? 'text-emerald-400 bg-emerald-500/20' : 'text-red-400 bg-red-500/20')}>
              {deltaPositive ? <TrendingUp className="w-3 h-3" /> : <TrendingDown className="w-3 h-3" />}
              {deltaPositive ? '+' : ''}{opt.recovery_delta_pct.toFixed(1)}%
            </span>
          </div>
        </div>
      </div>

      {/* Calcite penalty */}
      {opt.acid_penalty_total_usd > 0 && (
        <div className={cn('flex items-center gap-2 px-3 py-2 rounded-lg border', opt.acid_penalty_total_usd > 100 ? 'bg-red-500/10 border-red-500/30' : 'bg-amber-500/10 border-amber-500/30')}>
          <AlertTriangle className={cn('w-3.5 h-3.5 flex-shrink-0', opt.acid_penalty_total_usd > 100 ? 'text-red-400' : 'text-amber-400')} />
          <span className={cn('text-xs flex-1', opt.acid_penalty_total_usd > 100 ? 'text-red-500' : 'text-amber-500')}>
            {t('calcitePenalty')} <strong>${opt.acid_penalty_total_usd.toFixed(0)}</strong>
            <span className="text-ore-dim"> (${opt.acid_penalty_usd_per_t.toFixed(1)}/t)</span>
          </span>
          <span className={cn('text-xs font-bold px-1.5 py-0.5 rounded border', driverColors[opt.primary_driver] ?? driverColors.OPTIMAL)}>
            {driverLabels[opt.primary_driver] ?? opt.primary_driver}
          </span>
        </div>
      )}

      {/* Updated economics */}
      <div className="grid grid-cols-3 gap-2">
        <div className="p-2 rounded-lg bg-ore-elevated border border-ore-border/30 text-center">
          <div className="text-xs text-ore-dim mb-0.5">{t('updatedCost')}</div>
          <div className="text-sm font-mono font-semibold text-ore-text">${opt.updated_process_cost_usd.toFixed(0)}</div>
        </div>
        <div className="p-2 rounded-lg bg-ore-elevated border border-ore-border/30 text-center">
          <div className="text-xs text-ore-dim mb-0.5">{t('updatedRev')}</div>
          <div className="text-sm font-mono font-semibold text-ore-text">${opt.updated_revenue_usd.toFixed(0)}</div>
        </div>
        <div className={cn('p-2 rounded-lg border text-center', profitPositive ? 'bg-emerald-500/10 border-emerald-500/25' : 'bg-red-500/10 border-red-500/25')}>
          <div className="text-xs text-ore-dim mb-0.5">{t('updatedProfit')}</div>
          <div className={cn('text-sm font-mono font-semibold', profitPositive ? 'text-emerald-400' : 'text-red-400')}>
            {profitPositive ? '+' : ''}${opt.updated_profit_usd.toFixed(0)}
          </div>
        </div>
      </div>

      {/* ML-recommended params */}
      <div className="p-3 rounded-lg bg-ore-elevated border border-violet-500/30">
        <div className="flex items-center gap-2 mb-2">
          <Sparkles className="w-3.5 h-3.5 text-violet-400" />
          <span className="text-xs font-semibold text-violet-400 uppercase tracking-wider">{t('mlRecommendedParams')}</span>
          <span className="ml-auto text-xs text-ore-dim">R²={opt.model_confidence.toFixed(2)}</span>
        </div>
        <div className="grid grid-cols-4 gap-2 text-center">
          <div>
            <div className="text-sm font-mono font-semibold text-ore-text">{opt.reagent_kg_per_t.toFixed(0)} kg/t</div>
            <div className="text-xs text-ore-dim">Na₂SO₄</div>
          </div>
          <div>
            <div className="text-sm font-mono font-semibold text-ore-text">{opt.mill_time_hours.toFixed(1)}h</div>
            <div className="text-xs text-ore-dim">{t('bene')}</div>
          </div>
          <div>
            <div className="text-sm font-mono font-semibold text-ore-text">{opt.leach_temp_celsius.toFixed(0)}°C</div>
            <div className="text-xs text-ore-dim">{t('kiln')}</div>
          </div>
          <div>
            <div className="text-sm font-mono font-semibold text-ore-text">{opt.predicted_recovery_pct.toFixed(0)}%</div>
            <div className="text-xs text-ore-dim">{t('recovery')}</div>
          </div>
        </div>
      </div>
    </div>
  );
}

export function DecisionPanel({ batch }: DecisionPanelProps) {
  const { t } = useLanguage();

  if (!batch || !batch.decision) {
    return (
      <div className="rounded-xl bg-ore-surface border border-ore-border/60 backdrop-blur-sm p-6 shadow-sm">
        <div className="flex items-center gap-3 mb-4">
          <div className="p-2 rounded-lg bg-ore-elevated">
            <Brain className="w-5 h-5 text-ore-muted" />
          </div>
          <div>
            <h3 className="text-sm font-semibold text-ore-text">{t('aiDecisionSystem')}</h3>
            <p className="text-xs text-ore-muted">{t('waitingForBatch')}</p>
          </div>
        </div>
        <div className="h-32 flex items-center justify-center border-2 border-dashed border-ore-border rounded-lg">
          <span className="text-ore-muted text-sm">{t('noActiveDecision')}</span>
        </div>
      </div>
    );
  }

  const { decision, composition, sensor_reading, truck_number, weight_tons } = batch;
  const isProcess = decision.action === 'PROCESS';

  const clayDescriptions: Record<string, string> = {
    POLY:  t('polyDesc'),
    HEC:   t('hecDesc'),
    MIXED: t('mixedDesc'),
  };

  const driverLabels: Record<string, string> = {
    HIGH_CALCIUM:    t('highCa'),
    SILICA_HARDNESS: t('highSi'),
    HIGH_MOISTURE:   t('highMoisture'),
    OPTIMAL:         t('optimal'),
  };

  const sourceLabel: Record<string, string> = {
    AI:          t('mlModel'),
    AI_OVERRIDE: t('mlOverride'),
    ECONOMICS:   t('economics'),
  };
  const sourceColor: Record<string, string> = {
    AI:          'text-violet-400 bg-violet-500/20',
    AI_OVERRIDE: 'text-amber-400  bg-amber-500/20',
    ECONOMICS:   'text-sky-400    bg-sky-500/20',
  };
  const src = decision.decision_source ?? 'ECONOMICS';

  // K₂SO₄ credit from optimized params ($/t × weight)
  const k2so4Credit = decision.optimized_params
    ? decision.optimized_params.k2so4_credit_usd * weight_tons
    : null;

  return (
    <div
      className={cn(
        'rounded-xl border bg-ore-surface p-6 transition-all duration-500 shadow-sm',
        isProcess
          ? 'border-emerald-500/50 glow-success'
          : 'border-red-500/50 glow-danger'
      )}
    >
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <div className={cn('p-2 rounded-lg animate-pulse-glow', isProcess ? 'bg-emerald-500/20 text-emerald-400' : 'bg-red-500/20 text-red-400')}>
            <Brain className="w-5 h-5" />
          </div>
          <div>
            <h3 className="text-sm font-semibold text-ore-text">{t('aiDecision')}</h3>
            <p className="text-xs text-ore-muted">{t('truckLabel')} #{truck_number} · {weight_tons.toFixed(1)} t</p>
          </div>
        </div>
        <div className="flex items-center gap-2">
          <span className={cn('flex items-center gap-1 px-2 py-1 rounded text-xs font-semibold', sourceColor[src] ?? sourceColor.ECONOMICS)}>
            <Cpu className="w-3 h-3" />
            {sourceLabel[src] ?? src}
          </span>
          <div className={cn('flex items-center gap-2 px-3 py-1.5 rounded-full text-sm font-bold', isProcess ? 'bg-emerald-500/20 text-emerald-400' : 'bg-red-500/20 text-red-400')}>
            {isProcess ? <Check className="w-4 h-4" /> : <X className="w-4 h-4" />}
            {decision.action}
          </div>
        </div>
      </div>

      {/* Composition */}
      <div className="grid grid-cols-4 gap-2 mb-4 p-3 rounded-lg bg-ore-elevated">
        <div className="text-center">
          <div className="text-lg font-mono font-bold text-ore-gold">{composition.li_pct.toFixed(3)}%</div>
          <div className="text-xs text-ore-dim">Li</div>
        </div>
        <div className="text-center">
          <div className="text-lg font-mono font-bold text-emerald-400">{composition.k_pct.toFixed(2)}%</div>
          <div className="text-xs text-ore-dim">K</div>
        </div>
        <div className="text-center">
          <div className="text-lg font-mono font-bold text-yellow-400">{composition.ca_pct.toFixed(1)}%</div>
          <div className="text-xs text-ore-dim">Ca</div>
        </div>
        <div className="text-center">
          <div
            className="text-base font-mono font-bold text-ore-muted"
            title={clayDescriptions[composition.clay_type]}
          >
            {clayLabels[composition.clay_type] ?? composition.clay_type}
          </div>
          <div className="text-xs text-ore-dim">Clay</div>
        </div>
      </div>

      {/* XRF Sensor */}
      {sensor_reading && (
        <div className="mb-4 p-3 rounded-lg bg-ore-elevated border border-ore-border/30">
          <div className="flex items-center gap-1.5 mb-2">
            <Zap className="w-3.5 h-3.5 text-ore-muted" />
            <span className="text-xs font-semibold text-ore-muted uppercase tracking-wider">{t('xrfSensor')}</span>
            <span className="ml-auto text-xs text-ore-dim">
              {sensor_reading.scan_duration_ms} ms · quality {(sensor_reading.sensor_quality * 100).toFixed(0)}%
            </span>
          </div>
          <div className="grid grid-cols-3 gap-2 text-center">
            <div>
              <div className="text-xs text-ore-dim mb-0.5">{t('liRawCal')}</div>
              <div className="text-sm font-mono text-ore-gold">
                {sensor_reading.li_pct_raw.toFixed(3)}% → {sensor_reading.li_pct.toFixed(3)}%
              </div>
            </div>
            <div>
              <div className="text-xs text-ore-dim mb-0.5">{t('kRawCal')}</div>
              <div className="text-sm font-mono text-emerald-400">
                {sensor_reading.k_pct_raw.toFixed(2)}% → {sensor_reading.k_pct.toFixed(2)}%
              </div>
            </div>
            <div>
              <div className="text-xs text-ore-dim mb-0.5">{t('alSiFe')}</div>
              <div className="text-xs font-mono text-ore-muted">
                {sensor_reading.al_pct.toFixed(1)} / {sensor_reading.si_pct.toFixed(1)} / {sensor_reading.fe_pct.toFixed(1)}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* AI vs economics */}
      {decision.ai_prediction && (
        <div className="mb-4 p-2 rounded-lg bg-ore-elevated border border-violet-500/30 flex items-center justify-between text-xs">
          <div className="flex items-center gap-1.5 text-violet-400">
            <Cpu className="w-3.5 h-3.5" />
            <span>ML: <strong>{decision.ai_prediction.action}</strong> @ {(decision.ai_prediction.confidence * 100).toFixed(0)}%</span>
          </div>
          <div className="text-ore-dim">→</div>
          <div className={cn('font-semibold', src === 'ECONOMICS' ? 'text-sky-400' : 'text-violet-400')}>
            {src === 'ECONOMICS' ? t('economicsOverrodeMl') : src === 'AI_OVERRIDE' ? t('mlOverrodeEconomics') : t('mlConfirmed')}
          </div>
        </div>
      )}

      {/* Economics */}
      <div className="grid grid-cols-3 gap-3 mb-4">
        <div className="p-3 rounded-lg bg-ore-elevated">
          <div className="flex items-center gap-1.5 text-ore-muted mb-1">
            <DollarSign className="w-3.5 h-3.5" />
            <span className="text-xs">{t('processCost')}</span>
          </div>
          <div className="text-lg font-mono font-semibold text-ore-text">${decision.process_cost_usd.toFixed(0)}</div>
          <div className="text-xs text-ore-dim mt-0.5">{t('processCostDetail')}</div>
        </div>
        <div className="p-3 rounded-lg bg-ore-elevated">
          <div className="flex items-center gap-1.5 text-ore-muted mb-1">
            <DollarSign className="w-3.5 h-3.5" />
            <span className="text-xs">{t('revenue')}</span>
          </div>
          <div className="text-lg font-mono font-semibold text-ore-text">${decision.expected_revenue_usd.toFixed(0)}</div>
          <div className="text-xs text-ore-dim mt-0.5">
            Li₂CO₃{k2so4Credit !== null ? ` + K₂SO₄ $${k2so4Credit.toFixed(0)}` : ' + K₂SO₄'}
          </div>
        </div>
        <div className={cn('p-3 rounded-lg border', isProcess ? 'bg-emerald-500/10 border-emerald-500/30' : 'bg-red-500/10 border-red-500/30')}>
          <div className="flex items-center gap-1.5 text-ore-muted mb-1">
            <Percent className="w-3.5 h-3.5" />
            <span className="text-xs">{isProcess ? t('profit') : t('loss')}</span>
          </div>
          <div className={cn('text-lg font-mono font-bold', isProcess ? 'text-emerald-500' : 'text-red-500')}>
            {isProcess ? '+' : '-'}${Math.abs(decision.expected_profit_usd).toFixed(0)}
          </div>
        </div>
      </div>

      {/* Phase 2 Optimizer or rule-based params */}
      {isProcess && decision.optimizer_recommendation ? (
        <OptimizerSection opt={decision.optimizer_recommendation} />
      ) : (
        isProcess && decision.optimized_params && (
          <div className="p-3 rounded-lg bg-ore-gold/10 border border-ore-gold/20">
            <div className="flex items-center gap-2 mb-2">
              <Flame className="w-4 h-4 text-ore-gold" />
              <span className="text-xs font-semibold text-ore-gold uppercase tracking-wider">{t('roastingParams')}</span>
            </div>
            <div className="grid grid-cols-2 gap-2 mb-2">
              <div className="text-center p-2 rounded bg-ore-elevated">
                <div className="text-sm font-mono font-semibold text-ore-text">
                  {decision.optimized_params.roast_temp_celsius.toFixed(0)}°C
                </div>
                <div className="text-xs text-ore-dim">{t('kilnTemp')}</div>
              </div>
              <div className="text-center p-2 rounded bg-ore-elevated">
                <div className="text-sm font-mono font-semibold text-ore-text">
                  {(decision.optimized_params.na2so4_ratio * 1000).toFixed(0)} kg/t
                </div>
                <div className="text-xs text-ore-dim">{t('na2so4Dose')}</div>
              </div>
            </div>
            <div className="grid grid-cols-3 gap-2">
              <div className="text-center p-2 rounded bg-ore-elevated">
                <div className="text-sm font-mono font-semibold text-ore-text">
                  {decision.optimized_params.bene_recovery_pct.toFixed(1)}%
                </div>
                <div className="text-xs text-ore-dim">{t('beneRec')}</div>
              </div>
              <div className="text-center p-2 rounded bg-ore-elevated">
                <div className="text-sm font-mono font-semibold text-ore-text">
                  {decision.optimized_params.extraction_recovery_pct.toFixed(1)}%
                </div>
                <div className="text-xs text-ore-dim">{t('extraction')}</div>
              </div>
              <div className="text-center p-2 rounded bg-ore-elevated">
                <div className="text-sm font-mono font-semibold text-emerald-500">
                  {decision.optimized_params.expected_recovery_pct.toFixed(1)}%
                </div>
                <div className="text-xs text-ore-dim">{t('overall')}</div>
              </div>
            </div>
          </div>
        )
      )}

      {/* Reasoning */}
      <div className="mt-3 p-2 rounded bg-ore-elevated">
        <p className="text-xs text-ore-muted italic">"{decision.reasoning}"</p>
      </div>

      {/* Confidence bar */}
      <div className="mt-3 flex items-center gap-2">
        <div className="flex-1 h-1.5 bg-ore-elevated rounded-full overflow-hidden">
          <div
            className={cn('h-full rounded-full transition-all duration-500', isProcess ? 'bg-emerald-500' : 'bg-red-500')}
            style={{ width: `${(decision.confidence * 100).toFixed(0)}%` }}
          />
        </div>
        <span className="text-xs font-mono text-ore-muted">
          {(decision.confidence * 100).toFixed(0)}% {t('confidence')}
        </span>
      </div>
    </div>
  );
}
