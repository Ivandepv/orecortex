'use client';

import { createContext, useContext, useState, useEffect, type ReactNode } from 'react';
import { translations, type Lang, type TranslationKey } from '@/lib/i18n';

const STORAGE_KEY = 'orecortex-lang';

interface LanguageContextValue {
  lang: Lang;
  toggleLang: () => void;
  t: (key: TranslationKey) => string;
}

const LanguageContext = createContext<LanguageContextValue | null>(null);

export function LanguageProvider({ children }: { children: ReactNode }) {
  // Default to Spanish
  const [lang, setLang] = useState<Lang>('es');

  useEffect(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY) as Lang | null;
      if (saved === 'en' || saved === 'es') {
        setLang(saved);
        document.documentElement.setAttribute('lang', saved);
      } else {
        document.documentElement.setAttribute('lang', 'es');
      }
    } catch {
      // localStorage unavailable — keep default
    }
  }, []);

  function toggleLang() {
    setLang((prev) => {
      const next: Lang = prev === 'es' ? 'en' : 'es';
      try {
        localStorage.setItem(STORAGE_KEY, next);
        document.documentElement.setAttribute('lang', next);
      } catch {
        // ignore
      }
      return next;
    });
  }

  function t(key: TranslationKey): string {
    return translations[lang][key] as string;
  }

  return (
    <LanguageContext.Provider value={{ lang, toggleLang, t }}>
      {children}
    </LanguageContext.Provider>
  );
}

export function useLanguage(): LanguageContextValue {
  const ctx = useContext(LanguageContext);
  if (!ctx) throw new Error('useLanguage must be used within <LanguageProvider>');
  return ctx;
}
