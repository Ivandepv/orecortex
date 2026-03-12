import type { Metadata } from 'next';
import './globals.css';
import { Providers } from './Providers';

export const metadata: Metadata = {
  title: 'OreCortex | Simulador Li-Arcilla — Bacadéhuachi, Sonora',
  description: 'Plataforma de optimización de procesamiento mineral con IA. Bacadéhuachi, Sonora.',
  keywords: ['lithium', 'clay', 'mining', 'AI', 'optimization', 'Bacadéhuachi', 'Sonora', 'litio'],
};

// Sets data-theme BEFORE first paint to avoid flash
const themeScript = `
  (function() {
    try {
      var t = localStorage.getItem('orecortex-theme');
      if (t === 'light') document.documentElement.setAttribute('data-theme', 'light');
    } catch(e) {}
  })();
`;

// Sets html lang attribute from persisted preference (default: es)
const langScript = `
  (function() {
    try {
      var l = localStorage.getItem('orecortex-lang');
      document.documentElement.setAttribute('lang', (l === 'en' || l === 'es') ? l : 'es');
    } catch(e) {
      document.documentElement.setAttribute('lang', 'es');
    }
  })();
`;

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="es" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: themeScript }} />
        <script dangerouslySetInnerHTML={{ __html: langScript }} />
      </head>
      <body className="min-h-screen bg-ore-bg text-ore-text antialiased">
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
