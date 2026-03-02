'use client';

import { Sun, Moon } from 'lucide-react';
import type { Theme } from '@/hooks/useTheme';

interface ThemeToggleProps {
  theme: Theme;
  onToggle: () => void;
}

export function ThemeToggle({ theme, onToggle }: ThemeToggleProps) {
  return (
    <button
      onClick={onToggle}
      title={theme === 'dark' ? 'Switch to day mode' : 'Switch to night mode'}
      className="flex items-center gap-2 px-3 py-2 rounded-lg bg-ore-elevated border border-ore-border/60 text-ore-muted hover:text-ore-gold hover:border-ore-gold/40 transition-all text-sm font-medium"
    >
      {theme === 'dark' ? (
        <>
          <Sun className="w-4 h-4" />
          <span className="hidden sm:inline">Day</span>
        </>
      ) : (
        <>
          <Moon className="w-4 h-4" />
          <span className="hidden sm:inline">Night</span>
        </>
      )}
    </button>
  );
}
