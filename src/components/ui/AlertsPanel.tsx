'use client';

import { cn } from '@/lib/utils';
import { AlertCircle, CheckCircle2, Info, AlertTriangle } from 'lucide-react';
import type { Alert } from '@/types';
import { useLanguage } from '@/context/LanguageContext';

interface AlertsPanelProps {
  alerts: Alert[];
  maxVisible?: number;
}

const alertStyles = {
  INFO: {
    icon: Info,
    color: 'text-sky-400',
    bg: 'bg-sky-400/10',
    border: 'border-sky-400/20',
  },
  SUCCESS: {
    icon: CheckCircle2,
    color: 'text-emerald-400',
    bg: 'bg-emerald-400/10',
    border: 'border-emerald-400/20',
  },
  WARNING: {
    icon: AlertTriangle,
    color: 'text-amber-400',
    bg: 'bg-amber-400/10',
    border: 'border-amber-400/20',
  },
  ERROR: {
    icon: AlertCircle,
    color: 'text-red-400',
    bg: 'bg-red-400/10',
    border: 'border-red-400/20',
  },
};

function formatTime(timestamp: string): string {
  try {
    return new Date(timestamp).toLocaleTimeString('en-US', {
      hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false,
    });
  } catch {
    return timestamp;
  }
}

export function AlertsPanel({ alerts, maxVisible = 5 }: AlertsPanelProps) {
  const { t } = useLanguage();
  const visibleAlerts = alerts.slice(0, maxVisible);

  return (
    <div className="rounded-xl bg-ore-surface border border-ore-border/60 backdrop-blur-sm overflow-hidden shadow-sm">
      {/* Header */}
      <div className="px-4 py-3 border-b border-ore-border/40 flex items-center justify-between">
        <h3 className="text-sm font-semibold text-ore-text">{t('systemEvents')}</h3>
        <span className="text-xs text-ore-muted">{alerts.length} {t('totalCount')}</span>
      </div>

      {/* Alert list */}
      <div className="overflow-y-auto">
        {visibleAlerts.length === 0 ? (
          <div className="px-4 py-6 text-center text-ore-muted text-sm">
            {t('noEvents')}
          </div>
        ) : (
          <div className="divide-y divide-ore-border/20">
            {visibleAlerts.map((alert, index) => {
              const style = alertStyles[alert.type];
              const Icon = style.icon;

              return (
                <div
                  key={alert.id}
                  className={cn(
                    'px-4 py-3 flex items-start gap-3 transition-all duration-300',
                    index === 0 && 'animate-fade-in'
                  )}
                >
                  <div className={cn('p-1 rounded-md', style.bg)}>
                    <Icon className={cn('w-3.5 h-3.5', style.color)} />
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-sm text-ore-text leading-tight">{alert.message}</p>
                    <p className="text-xs text-ore-dim mt-0.5 font-mono">
                      {formatTime(alert.timestamp)}
                    </p>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}
