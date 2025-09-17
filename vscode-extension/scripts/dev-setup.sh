#!/bin/bash

# Development setup script for VS Code Extension
echo "🚀 Setting up Intelligent Refactoring Assistant VS Code Extension..."

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 16+ first."
    exit 1
fi

# Check if npm is installed
if ! command -v npm &> /dev/null; then
    echo "❌ npm is not installed. Please install npm first."
    exit 1
fi

# Check Node.js version
NODE_VERSION=$(node --version | cut -d'v' -f2 | cut -d'.' -f1)
if [ "$NODE_VERSION" -lt 16 ]; then
    echo "❌ Node.js version 16+ is required. Current version: $(node --version)"
    exit 1
fi

echo "✅ Node.js version: $(node --version)"

# Install dependencies
echo "📦 Installing dependencies..."
npm install

# Install VS Code Extension CLI if not present
if ! command -v vsce &> /dev/null; then
    echo "📦 Installing VS Code Extension CLI..."
    npm install -g vsce
fi

# Compile TypeScript
echo "🔨 Compiling TypeScript..."
npm run compile

if [ $? -eq 0 ]; then
    echo "✅ Compilation successful!"
else
    echo "❌ Compilation failed!"
    exit 1
fi

# Check if backend is running
echo "🔍 Checking backend service..."
if curl -s http://localhost:8000/health > /dev/null; then
    echo "✅ Backend service is running"
else
    echo "⚠️  Backend service is not running. Please start it with:"
    echo "   cd ../backend && python main.py"
fi

echo ""
echo "🎉 Setup complete!"
echo ""
echo "📋 Next steps:"
echo "1. Open this folder in VS Code"
echo "2. Press F5 to launch Extension Development Host"
echo "3. Test the extension in the new VS Code window"
echo ""
echo "🛠️  Available commands:"
echo "   npm run compile  - Compile TypeScript"
echo "   npm run watch    - Watch for changes"
echo "   npm run package  - Create VSIX package"
echo "   npm run lint     - Run linter"
echo ""
echo "🔧 Development tips:"
echo "   - Use Ctrl+Shift+P and search for 'Intelligent Refactoring' commands"
echo "   - Check the Output panel for extension logs"
echo "   - Use Developer Tools (Help > Toggle Developer Tools) for debugging"
