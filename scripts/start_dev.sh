#!/bin/bash

# Intelligent Refactoring Assistant - Development Startup Script

set -e

echo "🚀 Starting Intelligent Refactoring Assistant Development Environment"

# Check if we're in the right directory
if [ ! -f "README.md" ]; then
    echo "❌ Please run this script from the project root directory"
    exit 1
fi

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed"
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is required but not installed"
    exit 1
fi

echo "📦 Setting up backend environment..."

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install Python dependencies
echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r backend/requirements.txt

# Create necessary directories
mkdir -p data/chroma logs

echo "📦 Setting up frontend environment..."

# Install Node.js dependencies
cd frontend
if [ ! -d "node_modules" ]; then
    echo "Installing Node.js dependencies..."
    npm install
fi
cd ..

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️  Creating .env file from template..."
    cp .env.example .env
    echo "📝 Please edit .env file with your API keys before starting the services"
fi

echo "✅ Setup complete!"
echo ""
echo "🎯 To start the development servers:"
echo "   Backend:  cd backend && python main.py"
echo "   Frontend: cd frontend && npm start"
echo ""
echo "🌐 The application will be available at:"
echo "   Frontend: http://localhost:3000"
echo "   Backend:  http://localhost:8000"
echo "   API Docs: http://localhost:8000/docs"
echo ""
echo "📚 Don't forget to:"
echo "   1. Edit .env file with your API keys"
echo "   2. Review the README.md for detailed instructions"
