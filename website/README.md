# NeuroSec AI Website

A modern Next.js web application for the NeuroSec AI cybersecurity system.

## Features

- 🎯 **Landing Page**: Comprehensive project overview and features
- 📊 **Interactive Dashboard**: Real-time incident monitoring and threat analysis
- 🔍 **Incident Details**: Deep dive into individual incidents with scores and timelines
- 📋 **Automated Playbooks**: View AI-generated incident response procedures
- 🧠 **Neuro-Cognitive Analysis**: Visualize EEG-based threat detection
- 🎨 **Modern UI**: Dark theme with responsive design using Tailwind CSS

## Tech Stack

- **Framework**: Next.js 14
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **Charts**: Recharts
- **HTTP Client**: Axios
- **Runtime**: Node.js

## Prerequisites

- Node.js 16+ 
- npm or yarn
- NeuroSec AI Backend running (http://localhost:8000 by default)

## Installation

```bash
# Install dependencies
npm install

# Set environment variables (optional)
# Create .env.local file:
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Development

```bash
# Start development server
npm run dev

# Open browser
open http://localhost:3000
```

## Production Build

```bash
# Build for production
npm run build

# Start production server
npm start
```

## Environment Variables

Create a `.env.local` file in the website root:

```
# API Backend URL
NEXT_PUBLIC_API_URL=http://localhost:8000

# Optional: API Key for authentication
NEXT_PUBLIC_API_KEY=your-api-key-here
```

## Pages

- `/` - Landing page with features and architecture overview
- `/dashboard` - Main security dashboard with incident list and stats
- `/incident/[id]` - Individual incident detail page with playbook and attack graph

## Components

- `Header` - Navigation header with links
- `Footer` - Footer with links and copyright
- `StatCard` - Reusable statistics card
- `IncidentCard` - Individual incident card display

## API Integration

The website communicates with the NeuroSec AI backend:

- `GET /incidents` - Fetch all incidents
- `GET /incidents/{id}` - Fetch specific incident
- `GET /incidents/{id}/playbook` - Fetch incident playbook
- `GET /incidents/{id}/attack-graph` - Fetch attack graph
- `GET /anomalies` - Fetch anomalies
- `GET /stats` - Fetch dashboard statistics
- `POST /ingest` - Upload log files

## Styling

The website uses Tailwind CSS with custom dark theme:

- Dark background: `#0f172a`
- Card background: `#1e293b`
- Primary color: `#3b82f6` (Blue)
- Accent colors for severity levels

## Deployment

### Vercel (Recommended for Next.js)

```bash
npm i -g vercel
vercel
```

### Docker

Create a `Dockerfile`:

```dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build
EXPOSE 3000
CMD ["npm", "start"]
```

Build and run:

```bash
docker build -t neurosec-website .
docker run -p 3000:3000 -e NEXT_PUBLIC_API_URL=http://backend:8000 neurosec-website
```

### Traditional Server

```bash
npm run build
npm start
```

## Performance Optimization

- Images are optimized with Next.js Image component
- Code splitting and lazy loading built-in
- API calls cached where appropriate
- Dashboard auto-refreshes every 30 seconds

## Browser Support

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## Security

- CORS enabled for API communication
- Content Security Policy headers ready
- XSS protection via React
- No sensitive data stored in browser

## Troubleshooting

### Backend connection fails
- Ensure NeuroSec AI backend is running on `http://localhost:8000`
- Check `NEXT_PUBLIC_API_URL` environment variable
- Verify CORS settings in backend

### Dashboard shows no data
- Check if incidents exist in the backend
- Verify API endpoints are responding: `curl http://localhost:8000/incidents`
- Check browser console for API errors

### Build errors
- Clear `.next` folder: `rm -rf .next`
- Reinstall dependencies: `rm -rf node_modules && npm install`
- Check Node.js version: `node --version` (should be 16+)

## Contributing

1. Create a feature branch
2. Make your changes
3. Test locally
4. Submit a pull request

## License

See LICENSE file in root directory

## Support

For issues or questions, contact the NeuroSec AI team or create an issue in the project repository.
