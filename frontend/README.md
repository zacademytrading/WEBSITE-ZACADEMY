# 🎨 Frontend - ZAcademy AI Trading Engine

## Quick Start

```bash
# Install dependencies
npm install

# Create .env
cp .env.example .env
# Edit dengan backend URL

# Run development server
npm run dev
```

## Project Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── MainLayout.tsx    # Main layout component
│   │   ├── SignalCard.tsx    # Signal display component
│   │   └── TradingChart.tsx  # Chart component
│   │
│   ├── pages/
│   │   ├── Dashboard.tsx     # Main dashboard
│   │   └── ...               # Other pages
│   │
│   ├── services/
│   │   └── api.ts            # API client
│   │
│   ├── store/
│   │   └── index.ts          # Zustand state management
│   │
│   ├── types/
│   │   └── index.ts          # TypeScript definitions
│   │
│   ├── styles/
│   │   └── globals.css       # Global styles
│   │
│   ├── App.tsx               # Main app component
│   └── main.tsx              # Entry point
│
├── package.json              # NPM dependencies
├── vite.config.ts            # Vite configuration
├── tsconfig.json             # TypeScript configuration
├── tailwind.config.ts        # Tailwind configuration
├── .env.example              # Environment template
└── Dockerfile                # Docker configuration
```

## Available Scripts

```bash
# Development
npm run dev          # Start dev server (http://localhost:3000)

# Production
npm run build        # Build for production
npm run preview      # Preview production build

# Type checking
npm type-check       # Run TypeScript compiler

# Linting
npm run lint         # Run ESLint (if configured)
```

## Environment Variables

Key variables in `.env`:
- `REACT_APP_API_URL`: Backend API URL (http://localhost:8000/api)
- `REACT_APP_WS_PORT`: WebSocket port (8000)

## Component Documentation

### MainLayout
Main layout dengan sidebar & header
- Responsive navigation
- User authentication
- Real-time notifications

### SignalCard
Trading signal display component
- Confidence meter
- Entry/exit levels
- Technical data
- Grade indicator

### TradingChart
Interactive candlestick chart
- Multiple timeframes
- Technical overlays
- Zoom & pan

### Dashboard
Main page dengan:
- Real-time price
- Signal analysis
- Chart data
- PRO recommendations

## State Management (Zustand)

Stores tersedia:
- `useAuthStore`: User authentication
- `useSignalStore`: Trading signals
- `useMarketStore`: Market data
- `useUIStore`: UI state

```typescript
import { useAuthStore } from '@/store'
const { user, login, logout } = useAuthStore()
```

## Styling

- **Framework**: Tailwind CSS
- **Theme**: Dark mode (customizable)
- **Animations**: Framer Motion

## API Integration

```typescript
import { apiClient } from '@/services/api'

// Get signals
await apiClient.getScalpSignal()

// Get chart
await apiClient.getChartData('1h')

// WebSocket
ws = apiClient.connectPriceStream(onMessage)
```

## Performance

- Page load: < 2s
- Chart render: 60 FPS
- API response: < 500ms

## Browser Support

- Chrome/Edge: Latest 2 versions
- Firefox: Latest 2 versions
- Safari: Latest 2 versions
- Mobile: iOS Safari 12+, Chrome Android

## Build & Deployment

### Build for Production
```bash
npm run build
# Output: dist/ folder
```

### Deploy to Vercel
```bash
npm install -g vercel
vercel
```

### Deploy to Netlify
```bash
npm run build
# Drag dist/ folder to Netlify
```

### Deploy to PythonAnywhere
See `DEPLOYMENT_GUIDE.md`

## Troubleshooting

### Port already in use
```bash
# Kill process on port 3000
lsof -ti:3000 | xargs kill -9

# Or use different port
npm run dev -- --port 3001
```

### API not responding
- Check `.env` configuration
- Verify backend is running
- Check browser console

### Module not found
```bash
rm -rf node_modules package-lock.json
npm install
npm run dev
```

## Development Tips

1. Use React DevTools extension
2. Check application console for errors
3. Use Lighthouse for performance
4. Test responsiveness (F12 → Device mode)

## Type Safety

Strict TypeScript configuration:
- `strict: true`
- Full type coverage
- No `any` types

```bash
# Type check
npm run type-check
```

---

Made with ❤️ for professional traders
