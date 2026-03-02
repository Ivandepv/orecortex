import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: 'OreCortex | Li Clay Simulator — Bacadéhuachi, Sonora',
  description: 'AI-powered waste rejection for lithium clay processing plants. Bacadéhuachi, Sonora.',
  keywords: ['lithium', 'clay', 'mining', 'AI', 'optimization', 'Bacadéhuachi', 'Sonora'],
};

// Inline script: sets data-theme BEFORE first paint to avoid flash
const themeScript = `
  (function() {
    try {
      var t = localStorage.getItem('orecortex-theme');
      if (t === 'light') document.documentElement.setAttribute('data-theme', 'light');
    } catch(e) {}
  })();
`;

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: themeScript }} />
      </head>
      <body className="min-h-screen bg-ore-bg text-ore-text antialiased">
        {children}
      </body>
    </html>
  );
}
