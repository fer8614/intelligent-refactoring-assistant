#!/bin/bash

# Build and package VS Code Extension
echo "🚀 Building Intelligent Refactoring Assistant VS Code Extension..."

# Check if we're in the right directory
if [ ! -f "package.json" ]; then
    echo "❌ Error: package.json not found. Please run this script from the vscode-extension directory."
    exit 1
fi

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

echo "✅ Node.js version: $(node --version)"
echo "✅ npm version: $(npm --version)"

# Install dependencies if node_modules doesn't exist
if [ ! -d "node_modules" ]; then
    echo "📦 Installing dependencies..."
    npm install
    if [ $? -ne 0 ]; then
        echo "❌ Failed to install dependencies!"
        exit 1
    fi
else
    echo "✅ Dependencies already installed"
fi

# Install vsce if not present
if ! command -v vsce &> /dev/null; then
    echo "📦 Installing VS Code Extension CLI (vsce)..."
    npm install -g vsce
    if [ $? -ne 0 ]; then
        echo "❌ Failed to install vsce!"
        exit 1
    fi
fi

echo "✅ vsce version: $(vsce --version)"

# Clean previous build
echo "🧹 Cleaning previous build..."
rm -rf out/
rm -f *.vsix

# Compile TypeScript
echo "🔨 Compiling TypeScript..."
npm run compile
if [ $? -ne 0 ]; then
    echo "❌ TypeScript compilation failed!"
    exit 1
fi

echo "✅ TypeScript compilation successful"

# Run linter
echo "🔍 Running linter..."
npm run lint
if [ $? -ne 0 ]; then
    echo "⚠️  Linter found issues, but continuing with build..."
fi

# Check if backend is running (optional check)
echo "🔍 Checking backend service..."
if curl -s http://localhost:8000/health > /dev/null; then
    echo "✅ Backend service is running"
else
    echo "⚠️  Backend service is not running. Extension will work but with limited functionality."
    echo "   To start backend: cd ../backend && python main.py"
fi

# Package extension
echo "📦 Packaging extension..."
vsce package
if [ $? -ne 0 ]; then
    echo "❌ Extension packaging failed!"
    exit 1
fi

# Find the generated VSIX file
VSIX_FILE=$(ls -t *.vsix 2>/dev/null | head -n1)

if [ -n "$VSIX_FILE" ]; then
    echo "✅ Extension packaged successfully: $VSIX_FILE"
    echo ""
    echo "📋 Next steps:"
    echo "1. Install locally: code --install-extension $VSIX_FILE"
    echo "2. Publish to marketplace: vsce publish"
    echo "3. Share with team: Send the $VSIX_FILE file"
    echo ""
    echo "🔧 Development commands:"
    echo "   npm run compile  - Compile TypeScript"
    echo "   npm run watch    - Watch for changes"
    echo "   npm run lint     - Run linter"
    echo "   vsce package     - Package extension"
    echo "   vsce publish     - Publish to marketplace"
    echo ""
    echo "📊 Extension info:"
    ls -lh "$VSIX_FILE"
    echo ""
    echo "🎉 Build completed successfully!"
else
    echo "❌ No VSIX file found after packaging!"
    exit 1
fi
