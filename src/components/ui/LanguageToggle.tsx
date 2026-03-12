'use client';

import { Languages } from 'lucide-react';
import { useLanguage } from '@/context/LanguageContext';

export function LanguageToggle() {
  const { t, toggleLang } = useLanguage();

  return (
    <button
      onClick={toggleLang}
      title={t('langSwitchTitle')}
      className="flex items-center gap-2 px-3 py-2 rounded-lg bg-ore-elevated border border-ore-border/60 text-ore-muted hover:text-ore-gold hover:border-ore-gold/40 transition-all text-sm font-medium"
    >
      <Languages className="w-4 h-4" />
      <span className="hidden sm:inline font-semibold">{t('langSwitch')}</span>
    </button>
  );
}
