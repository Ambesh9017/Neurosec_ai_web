# NeuroSec AI Website - Project Structure & Guide

## Overview

A complete, production-ready Next.js website for the NeuroSec AI cybersecurity platform. Includes landing page, interactive dashboard, incident management, and documentation.

## 📁 Project Structure

```
website/
├── pages/                    # Next.js pages (routes)
│   ├── _app.tsx             # App wrapper with global setup
│   ├── _document.tsx        # HTML document structure
│   ├── index.tsx            # Landing page
│   ├── dashboard.tsx        # Main security dashboard
│   ├── docs.tsx             # Documentation page
│   ├── about.tsx            # About page
│   └── incident/
│       └── [id].tsx         # Dynamic incident detail page
│
├── components/              # Reusable React components
│   ├── Header.tsx           # Navigation header
│   ├── Footer.tsx           # Footer with links
│   ├── StatCard.tsx         # Statistics display card
│   └── IncidentCard.tsx     # Incident list card
│
├── lib/                     # Utilities and helpers
│   └── api.ts              # API client for backend communication
│
├── styles/                 # Global styles
│   └── globals.css         # Tailwind CSS configuration
│
├── public/                 # Static assets (favicon, images)
│
├── .env.example            # Environment variables template
├── .gitignore              # Git ignore rules
├── docker-compose.yml      # Docker Compose full stack
├── Dockerfile              # Docker image configuration
├── next.config.js          # Next.js configuration
├── package.json            # Dependencies and scripts
├── postcss.config.js       # PostCSS configuration
├── tailwind.config.js      # Tailwind CSS theme
├── tsconfig.json           # TypeScript configuration
├── vercel.json             # Vercel deployment config
└── README.md               # Project documentation
```

## 🚀 Getting Started

### 1. Installation

```bash
cd website
npm install
```

### 2. Configuration

Create `.env.local`:
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 3. Development

```bash
npm run dev
# Open http://localhost:3000
```

### 4. Production Build

```bash
npm run build
npm start
```

## 📄 Pages Guide

### Landing Page (`/`)
- **Purpose**: Project overview and feature showcase
- **Components**: Hero section, feature cards, architecture overview, CTA buttons
- **Key Sections**:
  - Hero: Main value proposition
  - Features: 6-card feature grid
  - Architecture: System pipeline explanation
  - CTA: Call to action to dashboard

### Dashboard (`/dashboard`)
- **Purpose**: Main incident monitoring interface
- **Features**:
  - Real-time statistics (total incidents, critical count, fidelity score)
  - Threat level overview
  - Filterable incident list
  - Quick action buttons
- **Auto-refresh**: Updates every 30 seconds
- **Filtering**: By severity level (all, critical, high, medium, low)

### Incident Detail (`/incident/[id]`)
- **Purpose**: Deep dive into specific incident
- **Tabs**:
  - Overview: Affected resources, timeline, score breakdown
  - Playbook: AI-generated response procedures
  - Attack Graph: Visual representation of attack chain
- **Displays**: Fidelity, cyber, and neuro scores with progress bars

### Documentation (`/docs`)
- **Purpose**: API reference and getting started guide
- **Sections**:
  - API reference with key endpoints
  - Getting started steps
  - Feature explanations
  - FAQ

### About (`/about`)
- **Purpose**: Project information and technology details
- **Sections**:
  - Project overview
  - Challenge and solution
  - Technology stack
  - Key innovations
  - Use cases
  - Privacy & security info

## 🧩 Components Guide

### Header
- Navigation bar with active page highlighting
- Logo with gradient
- Navigation links to all pages
- Responsive mobile menu (hidden, can be implemented)

### Footer
- 4-column layout with links and info
- Copyright notice
- Tech stack attribution

### StatCard
- Displays key metrics
- Supports trend indicators (up/down/neutral)
- Color-coded by type
- Optional icon

### IncidentCard
- Contains incident summary
- Shows three scores (fidelity, cyber, neuro)
- Severity badge with color coding
- Clickable to view details
- Displays affected resources count

## 🔗 API Integration

The website communicates with the Python FastAPI backend via `/lib/api.ts`:

### Available Methods

| Method | Endpoint | Purpose |
|--------|----------|---------|
| `getIncidents()` | GET /incidents | Fetch all incidents |
| `getIncidentById(id)` | GET /incidents/{id} | Fetch single incident |
| `getAnomalies()` | GET /anomalies | Fetch anomalies |
| `getStats()` | GET /stats | Dashboard statistics |
| `getAttackGraph(id)` | GET /incidents/{id}/attack-graph | Attack graph data |
| `getPlaybook(id)` | GET /incidents/{id}/playbook | Response playbook |
| `uploadLogs(files)` | POST /ingest | Upload and analyze logs |

## 🎨 Styling

### Tailwind CSS Theme

**Colors**:
- Dark Background: `#0f172a` (dark-bg)
- Card Background: `#1e293b` (dark-card)
- Primary: `#3b82f6` (blue)
- Success: `#10b981` (green)
- Warning: `#f59e0b` (amber)
- Danger: `#ef4444` (red)

### Custom Classes

```css
.btn               /* Base button styling */
.btn-primary       /* Blue primary button */
.btn-secondary     /* Dark secondary button */
.btn-danger        /* Red danger button */
.card              /* Dark card container */
.badge             /* Badge styling */
.badge-critical    /* Red severity badge */
.badge-high        /* Orange severity badge */
.badge-medium      /* Yellow severity badge */
.badge-low         /* Green severity badge */
.gradient-text     /* Blue-to-cyan gradient text */
.shadow-glow       /* Blue glow shadow effect */
```

## 📊 Dashboard Data Flow

```
Dashboard Page
    ↓
useEffect (on mount)
    ↓
api.getIncidents() + api.getStats()
    ↓
[incidentsData, statsData]
    ↓
State Update
    ↓
Render Components
    ↓
Incident Grid + Stat Cards
    ↓
Auto-refresh timer (30s)
```

## 🔄 Deployment Options

### Option 1: Vercel (Recommended)
```bash
npm i -g vercel
vercel
```

### Option 2: Docker
```bash
docker build -t neurosec-website .
docker run -p 3000:3000 -e NEXT_PUBLIC_API_URL=http://backend:8000 neurosec-website
```

### Option 3: Docker Compose
```bash
docker-compose up
```

### Option 4: Traditional Server
```bash
npm run build && npm start
```

## 🔒 Environment Variables

| Variable | Description | Example |
|----------|-------------|---------|
| NEXT_PUBLIC_API_URL | Backend API base URL | `http://localhost:8000` |
| NODE_ENV | Environment mode | `production` / `development` |

## 📱 Responsive Design

- **Mobile**: Full width, stacked layout
- **Tablet**: 2-column grid for incident cards
- **Desktop**: Full layout with optimized spacing

## ⚡ Performance Optimizations

- Code splitting with Next.js
- Image optimization (when added)
- API response caching where appropriate
- 30-second dashboard refresh interval
- CSS-in-JS with Tailwind

## 🧪 Testing

Create tests in `__tests__/` folder:

```bash
npm test
```

## 🐛 Troubleshooting

### Backend Connection Fails
1. Check if backend is running: `curl http://localhost:8000/incidents`
2. Verify `NEXT_PUBLIC_API_URL` in `.env.local`
3. Check CORS settings in backend

### No Data in Dashboard
1. Upload logs to backend
2. Verify incidents exist: `curl http://localhost:8000/incidents`
3. Check browser console for errors

### Build Errors
1. Clear `.next` folder: `rm -rf .next`
2. Reinstall dependencies: `rm -rf node_modules && npm install`
3. Check Node version: `node --version` (need 16+)

## 📚 Additional Resources

- [Next.js Documentation](https://nextjs.org/docs)
- [React Documentation](https://react.dev)
- [Tailwind CSS](https://tailwindcss.com)
- [TypeScript](https://www.typescriptlang.org)

## 🤝 Contributing

1. Create feature branch
2. Make changes
3. Test locally
4. Submit PR

## 📄 License

See LICENSE file in root directory

## 📞 Support

For issues or questions about the website, check:
1. This guide
2. Component documentation in code
3. API client implementation in `lib/api.ts`
4. Backend API documentation
