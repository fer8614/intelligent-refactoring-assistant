<div align="center">

# 🤖 REFACTOR AI

### Intelligent Code Analysis & AI-Powered Refactoring Assistant

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18+-61DAFB.svg)](https://reactjs.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5+-3178C6.svg)](https://www.typescriptlang.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](http://makeapullrequest.com)

[Features](#-key-features) • [Architecture](#-architecture) • [Quick Start](#-quick-start) • [Tech Stack](#-technology-stack) • [Contributing](#-contributing)

</div>

---

## 📖 Overview

An AI-powered refactoring assistant that provides **repository-wide code analysis** and intelligent refactoring suggestions integrated into CI/CD pipelines and code review processes.

The Intelligent Refactoring Assistant addresses the critical challenge of **technical debt management** in modern software development. Unlike existing tools that operate at file or snippet level, this assistant provides **holistic repository-wide analysis** combined with LLM intelligence to offer proactive refactoring suggestions.

## ✨ Key Features

<table>
<tr>
<td width="50%">

### 🧠 Repository-Wide Intelligence
- ✅ Complete codebase indexing and semantic understanding
- ✅ Cross-file dependency analysis
- ✅ Architectural pattern recognition
- ✅ Multi-language support (Python, JavaScript, TypeScript, and more)

</td>
<td width="50%">

### 🤖 AI-Powered Suggestions
- ✅ LLM-based refactoring recommendations (GPT-4, Claude)
- ✅ Context-aware code improvements
- ✅ Natural language explanations of technical debt
- ✅ Confidence scoring for suggestions

</td>
</tr>
<tr>
<td width="50%">

### 🔄 Proactive Integration
- ✅ CI/CD pipeline integration ready
- ✅ Automated code review suggestions
- ✅ Pull request enhancement
- ✅ VS Code extension available

</td>
<td width="50%">

### 📊 Technical Debt Visualization
- ✅ ROI calculations for refactoring efforts
- ✅ Technical debt metrics and tracking
- ✅ Business impact translation
- ✅ Interactive web dashboard

</td>
</tr>
</table>

## 🏗️ Architecture

```mermaid
graph TB
    A[Developer] --> B[VS Code Extension / Web UI]
    B --> C[FastAPI Backend]
    C --> D[Repository Analyzer]
    C --> E[LLM Service]
    C --> F[Refactoring Engine]
    D --> G[AST Parser]
    D --> H[Dependency Analyzer]
    E --> I[OpenAI GPT-4]
    E --> J[Anthropic Claude]
    F --> K[Technical Debt Calculator]
    F --> L[Impact Analyzer]
    K --> M[Metrics Dashboard]
    L --> M
```

### Core Pillars

1. **🔍 Repository-Wide Awareness**: Complete codebase indexing using RAG (Retrieval-Augmented Generation)
2. **⚡ Proactive CI/CD Integration**: Automated suggestions during code review process
3. **💼 Business Impact Translation**: Converting technical debt into business metrics

## 🛠️ Technology Stack

<table>
<tr>
<td>

**Backend**
- Python 3.9+
- FastAPI
- Uvicorn
- Pydantic

</td>
<td>

**Frontend**
- React 18
- TypeScript
- Material-UI
- Axios

</td>
<td>

**AI/ML**
- OpenAI GPT-4
- Anthropic Claude
- Python AST
- RAG Pattern

</td>
<td>

**DevOps**
- Git
- GitHub Actions
- Docker (planned)
- VS Code API

</td>
</tr>
</table>

## 🚀 Quick Start

### Prerequisites

- **Python** 3.9 or higher
- **Node.js** 16 or higher
- **Git**
- **OpenAI API Key** or **Anthropic API Key** ([Get one here](https://platform.openai.com/api-keys))

### Installation

**1. Clone the repository**
```bash
git clone https://github.com/YOUR_USERNAME/intelligent-refactoring-assistant.git
cd intelligent-refactoring-assistant
```

**2. Set up the backend**
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
cd backend
pip install -r requirements.txt
```

**3. Configure environment variables**
```bash
# Copy the example file to backend directory
cp .env.example .env

# Edit .env and add your API key (optional - can use mock mode)
# OPENAI_API_KEY=your_actual_api_key_here
# Or use mock mode for testing: DEFAULT_LLM_PROVIDER=mock
```

**4. Set up the frontend**
```bash
cd frontend
npm install
```

**5. Start the application**
```bash
# Terminal 1: Start backend (from backend directory)
cd backend
python main.py

# Terminal 2: Start frontend (from frontend directory)
cd frontend
npm start
```

**6. Open your browser**
```
http://localhost:3000
```

### 🎬 Quick Demo

1. **Analyze a repository**: Click "Analyze Repository" and select a local project
2. **View suggestions**: Browse AI-generated refactoring suggestions
3. **Apply refactoring**: Review and apply suggestions with one click
4. **Track metrics**: Monitor technical debt reduction over time

## 📁 Project Structure

```
intelligent-refactoring-assistant/
├── backend/
│   ├── app/
│   │   ├── core/                           # Core configuration
│   │   ├── api/                            # API endpoints (routes.py)
│   │   ├── models/                         # Pydantic data models
│   │   ├── services/                       # Business services
│   │   │   ├── repository_analyzer.py      # Repository-wide analysis
│   │   │   ├── refactoring_engine.py       # Refactoring logic
│   │   │   ├── llm_service.py              # LLM integration
│   │   │   ├── technical_debt_calculator.py # Technical debt metrics
│   │   │   ├── contextual_refactoring_engine.py # Context-aware refactoring
│   │   │   ├── dependency_analyzer.py      # Dependency graph analysis
│   │   │   ├── impact_analyzer.py          # Impact assessment
│   │   │   └── file_analyzer.py            # Individual file analysis
│   │   └── utils/                          # Utility functions
│   ├── tests/                              # Backend tests
│   ├── main.py                             # Application entry point
│   └── requirements.txt                    # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/                     # React components
│   │   ├── services/                       # API services
│   │   ├── hooks/                          # Custom hooks
│   │   └── utils/                          # Utility functions
│   ├── public/                             # Static assets
│   └── package.json                        # Node.js dependencies
├── vscode-extension/
│   ├── src/
│   │   ├── extension.ts                    # Extension entry point
│   │   ├── providers/                      # VS Code providers
│   │   └── services/                       # Extension services
│   ├── media/                              # Dashboard assets
│   ├── scripts/                            # Build scripts
│   └── package.json                        # Extension manifest
├── docs/                                   # Documentation
├── scripts/                                # Utility scripts
├── .env.example                            # Environment template
└── README.md
```

## 🤝 Contributing

Contributions are what make the open-source community amazing! Any contributions you make are **greatly appreciated**.

Please read our [Contributing Guidelines](CONTRIBUTING.md) for details on our code of conduct and the process for submitting pull requests.

**Quick contribution steps:**

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed guidelines.

## 📄 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

Free to use for personal and commercial projects.

## 🗺️ Roadmap

### ✅ Completed (MVP)
- [x] Project setup and architecture design
- [x] Core refactoring engine implementation
- [x] Repository indexing and analysis
- [x] LLM integration (OpenAI & Anthropic)
- [x] Web interface with React + TypeScript
- [x] Individual file analysis
- [x] Technical debt calculation
- [x] VS Code extension foundation

### 🚧 In Progress
- [ ] Enhanced contextual analysis
- [ ] Batch refactoring operations
- [ ] Real-time code suggestions

### 📋 Planned
- [ ] CI/CD pipeline integration (GitHub Actions)
- [ ] Advanced metrics dashboard
- [ ] Multi-repository analysis
- [ ] Team collaboration features
- [ ] Enterprise features and scaling
- [ ] Docker containerization
- [ ] API rate limiting and caching

## 💬 Support & Community

- **Issues**: Found a bug? [Open an issue](https://github.com/YOUR_USERNAME/intelligent-refactoring-assistant/issues)
- **Discussions**: Have questions? [Start a discussion](https://github.com/YOUR_USERNAME/intelligent-refactoring-assistant/discussions)
- **Documentation**: Check out our [detailed guides](docs/)

## ⭐ Show Your Support

If you find this project helpful, please consider giving it a ⭐ on GitHub!

---

<div align="center">

**Built with ❤️ by developers, for developers**

[Report Bug](https://github.com/YOUR_USERNAME/intelligent-refactoring-assistant/issues) • [Request Feature](https://github.com/YOUR_USERNAME/intelligent-refactoring-assistant/issues) • [Documentation](docs/)

</div>
