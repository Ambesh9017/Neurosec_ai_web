#!/bin/bash
# NeuroSec AI Website - Development Startup Script

echo "================================"
echo "NeuroSec AI Website"
echo "Development Startup Script"
echo "================================"
echo ""

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "📦 Installing dependencies..."
    npm install
    if [ $? -ne 0 ]; then
        echo "❌ Failed to install dependencies"
        exit 1
    fi
    echo "✅ Dependencies installed"
else
    echo "✅ Dependencies already installed"
fi

# Check if .env.local exists
if [ ! -f ".env.local" ]; then
    echo ""
    echo "⚠️  .env.local not found!"
    echo "Creating .env.local with defaults..."
    cat > .env.local << 'EOF'
# NeuroSec AI Backend URL
NEXT_PUBLIC_API_URL=http://localhost:8000
EOF
    echo "✅ Created .env.local"
    echo "📝 Edit .env.local if you need to change the API URL"
fi

echo ""
echo "🚀 Starting development server..."
echo "📱 URL: http://localhost:3000"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

npm run dev
