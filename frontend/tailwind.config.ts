import type { Config } from 'tailwindcss'

export default {
  darkMode: 'class',
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        // Matches the dark UI seen in screenshots
        bg: {
          base: '#0f0f11',
          card: '#17171c',
          elevated: '#1e1e26',
          border: '#2a2a35',
        },
        accent: {
          DEFAULT: '#6366f1',
          hover: '#4f46e5',
        },
        status: {
          analyzing: '#818cf8',
          completed: '#34d399',
          error: '#f87171',
          pending: '#6b7280',
        },
        correction: '#fbbf24',
        warning: '#f59e0b',
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        mono: ['JetBrains Mono', 'monospace'],
      },
    },
  },
  plugins: [],
} satisfies Config
