# Quick Setup Guide - NeuroSec AI Website

## ⚡ Get Started in 5 Minutes

### Prerequisites
- Node.js 16+ ([download](https://nodejs.org))
- Backend running on `http://localhost:8000`

### Step 1: Install Dependencies
```bash
cd NeuroSec\ AI/web/neurosec_ai/website
npm install
```

### Step 2: Create Environment File
Create `.env.local` in website folder:
```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Step 3: Start Development Server
```bash
npm run dev
```

### Step 4: Open Browser
Visit [http://localhost:3000](http://localhost:3000)

## 📊 What You'll See

1. **Landing Page** - Overview of NeuroSec AI
2. **Dashboard** - Real-time incident monitoring
3. **Incident Details** - Deep dive into threats
4. **Docs** - API reference and guides
5. **About** - Project information

## 🎯 Key Features

- ✅ Beautiful dark-themed UI
- ✅ Real-time incident dashboard
- ✅ Connected to Python backend
- ✅ Mobile responsive
- ✅ Production-ready code

## 🚀 Deploy to Production

### Using Vercel (1 click)
```bash
npx vercel
```

### Using Docker
```bash
docker build -t neurosec-website .
docker run -p 3000:3000 \
  -e NEXT_PUBLIC_API_URL=http://backend:8000 \
  neurosec-website
```

### Using Docker Compose (Full Stack)
```bash
docker-compose up
```

## ❓ Troubleshooting

### "Cannot reach backend"
- Check backend is running: `curl http://localhost:8000/incidents`
- Verify API URL in `.env.local`

### "Build fails"
- Clear cache: `rm -rf .next node_modules`
- Reinstall: `npm install`
- Check Node version: `node -v`

### "Homepage looks blank"
- Open developer tools (F12)
- Check Network tab for API errors
- Check backend logs

## 📚 More Information

- Full guide: [WEBSITE_GUIDE.md](WEBSITE_GUIDE.md)
- Project README: [README.md](README.md)
- Deployment guide: See `.env.example`

## 🎓 Learn Next.js Basics

The website is built with Next.js. Key concepts:

```javascript
// pages/example.tsx - Automatically becomes /example route
export default function Example() {
  return <h1>Hello World</h1>;
}

// Dynamic routes: pages/[id].tsx becomes /anything route
export default function Dynamic({ router }) {
  const { id } = router.query;
  return <h1>ID: {id}</h1>;
}

// API client usage
import { api } from '@/lib/api';
const incidents = await api.getIncidents();
```

## 🎨 Customizing Styles

Edit `tailwind.config.js` to change colors:

```javascript
theme: {
  extend: {
    colors: {
      'primary': '#YOUR_COLOR',
      'dark-bg': '#YOUR_COLOR',
      // ...
    }
  }
}
```

## 🔗 Useful Commands

```bash
# Development
npm run dev              # Start dev server

# Production
npm run build            # Build for production
npm start               # Start production server

# Code quality
npm run lint            # Run ESLint

# Export static site
npm run export          # Generate static HTML
```

## 📞 Need Help?

1. Check dashboard for API errors (F12)
2. Review WEBSITE_GUIDE.md for detailed info
3. Check backend logs for issues
4. Verify environment variables

---

**Next Steps:**
1. ✅ Setup complete!
2. 🚀 Start backend if not running
3. 📊 Visit http://localhost:3000/dashboard
4. 📤 Upload logs to see incidents
5. 🔍 Explore incident details

Happy hacking! 🔒
