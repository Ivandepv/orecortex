'use client';

import { Sun, Moon } from 'lucide-react';
import type { Theme } from '@/hooks/useTheme';
import { useLanguage } from '@/context/LanguageContext';

interface ThemeToggleProps {
  theme: Theme;
  onToggle: () => void;
}

export function ThemeToggle({ theme, onToggle }: ThemeToggleProps) {
  const { t } = useLanguage();

  return (
    <button
      onClick={onToggle}
      title={theme === 'dark' ? t('dayMode') : t('nightMode')}
      className="flex items-center gap-2 px-3 py-2 rounded-lg bg-ore-elevated border border-ore-border/60 text-ore-muted hover:text-ore-gold hover:border-ore-gold/40 transition-all text-sm font-medium"
    >
      {theme === 'dark' ? (
        <>
          <Sun className="w-4 h-4" />
          <span className="hidden sm:inline">{t('day')}</span>
        </>
      ) : (
        <>
          <Moon className="w-4 h-4" />
          <span className="hidden sm:inline">{t('night')}</span>
        </>
      )}
    </button>
  );
}
