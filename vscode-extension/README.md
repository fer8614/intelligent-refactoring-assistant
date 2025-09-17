# Intelligent Refactoring Assistant - VS Code Extension

## 🚀 Overview

The Intelligent Refactoring Assistant VS Code extension brings AI-powered code analysis and refactoring suggestions directly into your development environment. Get repository-wide insights, technical debt calculations, and intelligent refactoring recommendations without leaving your editor.

## ✨ Features

### 🔍 **Repository-Wide Analysis**
- Analyze entire workspace for technical debt and code quality issues
- Get comprehensive metrics and insights across all supported files
- Track technical debt trends over time

### 🤖 **AI-Powered Refactoring Suggestions**
- Context-aware refactoring recommendations
- Confidence scoring for each suggestion
- Detailed explanations of proposed changes
- Support for multiple programming languages

### 📊 **Technical Debt Visualization**
- Interactive sidebar showing technical debt breakdown
- Categorized issues with severity levels
- Cost and time estimates for debt resolution
- Actionable recommendations

### ⚡ **Real-Time Code Actions**
- Right-click context menu integration
- Inline refactoring suggestions
- Quick fixes and code improvements
- Extract method/variable suggestions

### 🎯 **Language Support**
- Python
- JavaScript/TypeScript
- Java
- C/C++
- C#
- Go
- Rust
- PHP
- Ruby

## 📦 Installation

### From VS Code Marketplace
1. Open VS Code
2. Go to Extensions (Ctrl+Shift+X)
3. Search for "Intelligent Refactoring Assistant"
4. Click Install

### From VSIX Package
1. Download the `.vsix` file
2. Open VS Code
3. Run command: `Extensions: Install from VSIX...`
4. Select the downloaded file

## 🛠️ Setup

### Prerequisites
1. **Backend Service**: The extension requires the Intelligent Refactoring Assistant backend service to be running
2. **Python 3.9+**: For the backend service
3. **Node.js 16+**: For the frontend components

### Backend Setup
1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd Refactor
   ```

2. Set up Python environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r backend/requirements.txt
   ```

3. Start the backend service:
   ```bash
   cd backend
   python main.py
   ```

The backend will start on `http://localhost:8000` by default.

### Extension Configuration
Open VS Code settings and configure:

- **Backend URL**: `http://localhost:8000` (default)
- **Auto Analyze**: Enable automatic analysis on file save
- **Max File Size**: Maximum file size to analyze (1MB default)
- **Exclude Patterns**: Patterns to exclude from analysis

## 🎮 Usage

### Quick Start
1. Open a workspace/project in VS Code
2. Open the Command Palette (Ctrl+Shift+P)
3. Run: `Intelligent Refactoring: Analyze Workspace`
4. View results in the sidebar panels

### Available Commands

| Command | Description | Shortcut |
|---------|-------------|----------|
| `Analyze Workspace` | Analyze entire workspace | - |
| `Analyze Current File` | Analyze the active file | - |
| `Get Refactoring Suggestions` | Get AI suggestions for selected code | - |
| `Show Technical Debt Report` | Display technical debt metrics | - |
| `Open Dashboard` | Open the refactoring dashboard | - |

### Context Menu Actions
Right-click on code to access:
- **Get AI Refactoring Suggestions**: Get intelligent suggestions for selected code
- **Analyze Current File**: Analyze the current file for issues
- **Extract Method**: Quick extract method refactoring
- **Extract Variable**: Quick extract variable refactoring

### Sidebar Panels

#### Technical Debt Panel
- **Summary**: Total debt hours and cost
- **By Category**: Debt breakdown by type
- **Issues**: Individual technical debt items
- **Recommendations**: Suggested actions

#### Refactoring Suggestions Panel
- **Priority Groups**: Suggestions grouped by priority
- **Detailed Information**: Confidence, effort, and impact estimates
- **One-Click Apply**: Apply suggestions directly

## 🔧 Configuration

### Extension Settings

```json
{
  "intelligentRefactoring.enabled": true,
  "intelligentRefactoring.backendUrl": "http://localhost:8000",
  "intelligentRefactoring.autoAnalyze": false,
  "intelligentRefactoring.maxFileSize": 1048576,
  "intelligentRefactoring.excludePatterns": [
    "node_modules",
    ".git",
    "__pycache__",
    "dist",
    "build"
  ]
}
```

### Backend Configuration
Configure the backend service via `.env` file:

```env
# AI/LLM Configuration
OPENAI_API_KEY=your_openai_key_here
ANTHROPIC_API_KEY=your_anthropic_key_here
DEFAULT_LLM_PROVIDER=openai

# Analysis Configuration
MAX_FILE_SIZE=1048576
SUPPORTED_EXTENSIONS=.py,.js,.ts,.java,.cpp,.c,.cs,.go,.rs,.php,.rb
```

## 🎯 Use Cases

### 1. Code Review Preparation
- Analyze changes before creating pull requests
- Identify potential issues and technical debt
- Get suggestions for code improvements

### 2. Legacy Code Modernization
- Assess technical debt in existing codebases
- Get prioritized refactoring recommendations
- Track improvement progress over time

### 3. Team Code Quality
- Establish coding standards and best practices
- Monitor technical debt across projects
- Share refactoring insights with team members

### 4. Learning and Development
- Learn refactoring patterns and techniques
- Understand code quality principles
- Get explanations for suggested improvements

## 🔍 Troubleshooting

### Common Issues

#### Extension Not Working
1. Check if backend service is running: `curl http://localhost:8000/health`
2. Verify extension settings in VS Code
3. Check VS Code Developer Console for errors

#### Backend Connection Failed
1. Ensure backend is running on correct port
2. Check firewall settings
3. Verify backend URL in extension settings

#### No Suggestions Appearing
1. Ensure file type is supported
2. Check if file is excluded by patterns
3. Verify file size is within limits

### Debug Mode
Enable debug logging:
1. Open VS Code settings
2. Search for "intelligentRefactoring"
3. Enable debug mode
4. Check Output panel for logs

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guide](../CONTRIBUTING.md) for details.

### Development Setup
1. Clone the repository
2. Install dependencies: `npm install`
3. Open in VS Code: `code .`
4. Press F5 to launch Extension Development Host

### Building
```bash
npm run compile
npm run package
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](../LICENSE) file for details.

## 🆘 Support

- **Issues**: [GitHub Issues](https://github.com/your-repo/issues)
- **Documentation**: [Full Documentation](https://your-docs-site.com)
- **Community**: [Discord Server](https://discord.gg/your-server)

## 🎉 Acknowledgments

- Built with the VS Code Extension API
- Powered by FastAPI and React
- AI integration with OpenAI and Anthropic
- Code analysis using Python AST

---

**Happy Refactoring!** 🚀
