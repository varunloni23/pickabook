#!/bin/bash

# Quick development setup script

echo "🚀 Photo Personalizer - Quick Setup"
echo "===================================="
echo ""

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 18+ first."
    exit 1
fi

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.10+ first."
    exit 1
fi

echo "✅ Prerequisites checked"
echo ""

# Setup Frontend
echo "📦 Installing frontend dependencies..."
npm install
if [ $? -ne 0 ]; then
    echo "❌ Frontend installation failed"
    exit 1
fi
echo "✅ Frontend dependencies installed"
echo ""

# Setup Backend
echo "🐍 Setting up backend..."
cd backend

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip --quiet

# Install dependencies
echo "Installing Python dependencies (this may take a few minutes)..."
pip install -r requirements.txt --quiet
if [ $? -ne 0 ]; then
    echo "❌ Backend installation failed"
    exit 1
fi

# Create necessary directories
mkdir -p uploads outputs models

echo "✅ Backend setup complete"
cd ..
echo ""

# Create .env files if they don't exist
if [ ! -f ".env.local" ]; then
    echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local
    echo "✅ Created .env.local"
fi

if [ ! -f "backend/.env" ]; then
    cat > backend/.env << EOF
MODEL_CACHE_DIR=./models
UPLOAD_DIR=./uploads
OUTPUT_DIR=./outputs
DEVICE=cpu
EOF
    echo "✅ Created backend/.env"
fi

echo ""
echo "🎉 Setup complete!"
echo ""
echo "To start the application:"
echo "  1. Start backend:  cd backend && ./start.sh"
echo "  2. Start frontend: npm run dev"
echo ""
echo "Then visit: http://localhost:3000"
