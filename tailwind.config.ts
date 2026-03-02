import type { Config } from 'tailwindcss';

const config: Config = {
  content: [
    './src/pages/**/*.{js,ts,jsx,tsx,mdx}',
    './src/components/**/*.{js,ts,jsx,tsx,mdx}',
    './src/app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        // OreCortex identity — CSS variable driven (auto light/dark)
        ore: {
          bg:          'rgb(var(--ore-bg-rgb)   / <alpha-value>)',
          surface:     'rgb(var(--ore-surface-rgb) / <alpha-value>)',
          elevated:    'rgb(var(--ore-elevated-rgb) / <alpha-value>)',
          border:      'rgb(var(--ore-border-rgb) / <alpha-value>)',
          text:        'rgb(var(--ore-text-rgb)  / <alpha-value>)',
          muted:       'rgb(var(--ore-muted-rgb) / <alpha-value>)',
          dim:         'rgb(var(--ore-dim-rgb)   / <alpha-value>)',
          gold:        'rgb(var(--ore-gold-rgb)  / <alpha-value>)',
          'gold-dim':  'rgb(var(--ore-gold-dim-rgb) / <alpha-value>)',
        },
        // Status colors (universal)
        status: {
          process: '#22c55e',
          reject: '#ef4444',
          warning: '#f59e0b',
          idle: '#6b7280',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        mono: ['JetBrains Mono', 'monospace'],
      },
      animation: {
        'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'flow':       'flow 2s linear infinite',
        'glow':       'glow 2s ease-in-out infinite alternate',
        'slide-up':   'slideUp 0.3s ease-out',
        'fade-in':    'fadeIn 0.3s ease-out',
        'bounce-in':  'bounceIn 0.5s ease-out',
      },
      keyframes: {
        flow: {
          '0%':   { strokeDashoffset: '24' },
          '100%': { strokeDashoffset: '0' },
        },
        glow: {
          '0%':   { filter: 'drop-shadow(0 0 2px currentColor)' },
          '100%': { filter: 'drop-shadow(0 0 8px currentColor)' },
        },
        slideUp: {
          '0%':   { transform: 'translateY(10px)', opacity: '0' },
          '100%': { transform: 'translateY(0)', opacity: '1' },
        },
        fadeIn: {
          '0%':   { opacity: '0' },
          '100%': { opacity: '1' },
        },
        bounceIn: {
          '0%':   { transform: 'scale(0.9)', opacity: '0' },
          '50%':  { transform: 'scale(1.02)' },
          '100%': { transform: 'scale(1)', opacity: '1' },
        },
      },
    },
  },
  plugins: [],
};

export default config;
