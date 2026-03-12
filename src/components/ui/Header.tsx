'use client';

import Image from 'next/image';
import { cn } from '@/lib/utils';
import { Play, Pause, RotateCcw, Gauge, Circle, Wifi, WifiOff } from 'lucide-react';
import { ThemeToggle } from './ThemeToggle';
import { LanguageToggle } from './LanguageToggle';
import { useTheme } from '@/hooks/useTheme';
import { useLanguage } from '@/context/LanguageContext';
import type { WsStatus } from '@/hooks/useSimulation';

interface HeaderProps {
  isRunning: boolean;
  speed: number;
  wsStatus: WsStatus;
  onStart: () => void;
  onStop: () => void;
  onReset: () => void;
  onSpeedChange: (speed: number) => void;
}

const wsColors: Record<WsStatus, string> = {
  connecting:   'text-amber-400 bg-amber-500/20',
  connected:    'text-emerald-400 bg-emerald-500/20',
  disconnected: 'text-ore-muted bg-ore-elevated/60',
  error:        'text-red-400 bg-red-500/20',
};

export function Header({
  isRunning,
  speed,
  wsStatus,
  onStart,
  onStop,
  onReset,
  onSpeedChange,
}: HeaderProps) {
  const { theme, toggleTheme } = useTheme();
  const { t } = useLanguage();
  const isConnected = wsStatus === 'connected';

  const wsLabels: Record<WsStatus, string> = {
    connecting:   t('connecting'),
    connected:    t('connected'),
    disconnected: t('disconnected'),
    error:        t('apiError'),
  };

  return (
    <header className="h-16 bg-ore-surface/90 border-b border-ore-border/60 backdrop-blur-sm px-6 flex items-center justify-between shadow-sm">
      {/* Logo and title */}
      <div className="flex items-center gap-4">
        <div className="flex items-center gap-3">
          <Image
            src="/orecortex.png"
            alt="OreCortex logo"
            width={40}
            height={40}
            className="rounded-xl"
            unoptimized
          />
          <div>
            <h1 className="text-lg font-bold text-ore-text tracking-tight">OreCortex</h1>
            <p className="text-xs text-ore-muted -mt-0.5">{t('subtitle')}</p>
          </div>
        </div>

        {/* Live indicator */}
        <div
          className={cn(
            'flex items-center gap-2 px-3 py-1.5 rounded-full text-xs font-medium transition-all',
            isRunning
              ? 'bg-emerald-500/20 text-emerald-400'
              : 'bg-ore-elevated/60 text-ore-muted'
          )}
        >
          <Circle
            className={cn(
              'w-2 h-2',
              isRunning ? 'fill-emerald-400 animate-pulse' : 'fill-ore-dim'
            )}
          />
          {isRunning ? t('live') : t('paused')}
        </div>

        {/* API connection status */}
        <div
          className={cn(
            'flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-medium transition-all',
            wsColors[wsStatus]
          )}
        >
          {isConnected ? <Wifi className="w-3 h-3" /> : <WifiOff className="w-3 h-3" />}
          {wsLabels[wsStatus]}
        </div>
      </div>

      {/* Controls */}
      <div className="flex items-center gap-3">
        {/* Language toggle */}
        <LanguageToggle />

        {/* Theme toggle */}
        <ThemeToggle theme={theme} onToggle={toggleTheme} />

        {/* Speed control */}
        <div className="flex items-center gap-2 px-3 py-1.5 bg-ore-elevated border border-ore-border/40 rounded-lg">
          <Gauge className="w-4 h-4 text-ore-muted" />
          <select
            value={speed}
            onChange={(e) => onSpeedChange(Number(e.target.value))}
            className="bg-transparent text-sm text-ore-text font-medium cursor-pointer outline-none"
          >
            <option value={0.5}>0.5x</option>
            <option value={1}>1x</option>
            <option value={2}>2x</option>
            <option value={5}>5x</option>
          </select>
        </div>

        {/* Play/Pause button */}
        <button
          onClick={isRunning ? onStop : onStart}
          disabled={!isConnected}
          className={cn(
            'flex items-center gap-2 px-4 py-2 rounded-lg font-medium text-sm transition-all disabled:opacity-40 disabled:cursor-not-allowed',
            isRunning
              ? 'bg-amber-500/20 text-amber-400 hover:bg-amber-500/30 border border-amber-500/30'
              : 'bg-ore-gold/20 text-ore-gold hover:bg-ore-gold/30 border border-ore-gold/30'
          )}
        >
          {isRunning ? (
            <><Pause className="w-4 h-4" />{t('pause')}</>
          ) : (
            <><Play className="w-4 h-4" />{t('start')}</>
          )}
        </button>

        {/* Reset button */}
        <button
          onClick={onReset}
          disabled={!isConnected}
          className="flex items-center gap-2 px-4 py-2 rounded-lg bg-ore-elevated border border-ore-border/40 text-ore-text hover:border-ore-border transition-all font-medium text-sm disabled:opacity-40 disabled:cursor-not-allowed"
        >
          <RotateCcw className="w-4 h-4" />
          {t('reset')}
        </button>
      </div>
    </header>
  );
}
