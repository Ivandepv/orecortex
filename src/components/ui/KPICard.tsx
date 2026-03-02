'use client';

import { cn } from '@/lib/utils';
import { TrendingUp, TrendingDown, Minus } from 'lucide-react';

interface KPICardProps {
  title: string;
  value: string | number;
  unit?: string;
  change?: number;
  trend?: 'up' | 'down' | 'neutral';
  icon?: React.ReactNode;
  color?: 'brand' | 'success' | 'warning' | 'danger';
  size?: 'sm' | 'md' | 'lg';
}

// Card border — subtle accent, readable on both light and dark
const colorBorder = {
  brand:   'border-ore-gold/40',
  success: 'border-emerald-400/40',
  warning: 'border-amber-400/40',
  danger:  'border-red-400/40',
};

// Value + icon colour
const colorText = {
  brand:   'text-ore-gold',
  success: 'text-emerald-500',
  warning: 'text-amber-500',
  danger:  'text-red-500',
};

// Icon container background — kept subtle but visible on both themes
const colorIconBg = {
  brand:   'bg-ore-gold/15 text-ore-gold',
  success: 'bg-emerald-500/15 text-emerald-500',
  warning: 'bg-amber-500/15  text-amber-500',
  danger:  'bg-red-500/15    text-red-500',
};

const trendColors = {
  up:      'text-emerald-500',
  down:    'text-red-500',
  neutral: 'text-ore-muted',
};

export function KPICard({
  title,
  value,
  unit,
  change,
  trend = 'neutral',
  icon,
  color = 'brand',
  size = 'md',
}: KPICardProps) {
  const TrendIcon = trend === 'up' ? TrendingUp : trend === 'down' ? TrendingDown : Minus;

  return (
    <div
      className={cn(
        // Solid base — white in light, dark navy in dark — never transparent
        'relative rounded-xl border bg-ore-surface shadow-sm transition-all duration-300 hover:scale-[1.02] hover:shadow-md',
        colorBorder[color],
        size === 'sm' && 'p-3',
        size === 'md' && 'p-4',
        size === 'lg' && 'p-5'
      )}
    >
      {/* Header */}
      <div className="flex items-center justify-between mb-2">
        <span className="text-xs font-medium text-ore-muted uppercase tracking-wider">
          {title}
        </span>
        {icon && (
          <div className={cn('p-1.5 rounded-lg', colorIconBg[color])}>
            {icon}
          </div>
        )}
      </div>

      {/* Value */}
      <div className="flex items-baseline gap-1">
        <span
          className={cn(
            'font-mono font-bold tracking-tight',
            colorText[color],
            size === 'sm' && 'text-xl',
            size === 'md' && 'text-2xl',
            size === 'lg' && 'text-3xl'
          )}
        >
          {value}
        </span>
        {unit && (
          <span className="text-sm text-ore-muted font-medium">{unit}</span>
        )}
      </div>

      {/* Change indicator */}
      {change !== undefined && (
        <div className={cn('flex items-center gap-1 mt-2', trendColors[trend])}>
          <TrendIcon className="w-3 h-3" />
          <span className="text-xs font-medium">
            {trend === 'up' ? '+' : ''}
            {change.toFixed(1)}%
          </span>
        </div>
      )}
    </div>
  );
}
