# Getting Started with Intelligent Refactoring Assistant

## 🚀 Quick Start

The Intelligent Refactoring Assistant MVP is now ready! Follow these steps to get it running:

### Prerequisites

- **Python 3.9+** - For the backend API
- **Node.js 16+** - For the React frontend
- **Git** - For version control
- **API Key** - OpenAI or Anthropic API key for LLM functionality

### 1. Environment Setup

```bash
# Make the startup script executable (if not already)
chmod +x scripts/start_dev.sh

# Run the development setup script
./scripts/start_dev.sh
```

This script will:
- Create a Python virtual environment
- Install all backend dependencies
- Install all frontend dependencies
- Create necessary directories
- Copy the environment template

### 2. Configure API Keys

Edit the `.env` file with your API keys:

```bash
# Copy the example environment file
cp .env.example .env

# Edit with your preferred editor
nano .env
```

**Required configuration:**
```env
# Choose your LLM provider
DEFAULT_LLM_PROVIDER=openai
OPENAI_API_KEY=your_openai_api_key_here

# OR use Anthropic
# DEFAULT_LLM_PROVIDER=anthropic
# ANTHROPIC_API_KEY=your_anthropic_api_key_here
```

### 3. Start the Services

#### Backend (Terminal 1)
```bash
cd backend
source ../venv/bin/activate  # Activate virtual environment
python main.py
```

The backend will start at: `http://localhost:8000`

#### Frontend (Terminal 2)
```bash
cd frontend
npm start
```

The frontend will start at: `http://localhost:3000`

### 4. Access the Application

- **Web Interface**: http://localhost:3000
- **API Documentation**: http://localhost:8000/docs
- **API Health Check**: http://localhost:8000/health

## 🎯 What You Can Do

### 1. Repository Analysis
- Navigate to the "Analyze Repository" section
- Enter a local repository path (e.g., `/path/to/your/project`)
- Get comprehensive code quality analysis and technical debt reports

### 2. Code Refactoring
- Go to "Refactoring Suggestions"
- Paste code snippets for AI-powered refactoring suggestions
- Apply suggestions directly or copy the improved code

### 3. Technical Debt Reports
- Access "Technical Debt Report" for business impact analysis
- Get ROI calculations and prioritized improvement recommendations

## 🛠️ Development Features

### Backend Features ✅
- **FastAPI REST API** with comprehensive endpoints
- **LLM Integration** (OpenAI GPT-4 / Anthropic Claude)
- **Repository Analysis** with Python AST parsing
- **Code Quality Metrics** calculation
- **Technical Debt Assessment** with business impact
- **Refactoring Engine** with rule-based and AI suggestions
- **File Processing** utilities with encoding detection
- **Comprehensive Logging** and error handling

### Frontend Features ✅
- **Modern React UI** with TypeScript
- **Material-UI Components** for professional design
- **Responsive Design** for desktop and mobile
- **Code Syntax Highlighting** for multiple languages
- **Real-time Analysis** with loading states
- **Interactive Dashboards** with metrics visualization
- **Error Handling** with user-friendly messages

### Architecture Highlights ✅
- **Repository-Wide Analysis** - Complete codebase understanding
- **AI-Powered Suggestions** - Context-aware refactoring recommendations
- **Business Impact Translation** - Technical debt in business terms
- **Modular Design** - Extensible and maintainable codebase
- **API-First Approach** - Separate frontend and backend for flexibility

## 📊 Testing the MVP

### Sample Test Cases

1. **Test with a Python Project**:
   ```bash
   # Use this project itself as a test
   Repository Path: /path/to/intelligent-refactoring-assistant
   ```

2. **Test with Code Snippet**:
   ```python
   def calculate_total(items):
       total = 0
       for item in items:
           if item.price > 0:
               if item.discount > 0:
                   total += item.price - (item.price * item.discount / 100)
               else:
                   total += item.price
       return total
   ```

3. **Expected Results**:
   - Code complexity analysis
   - Refactoring suggestions (extract method, simplify conditionals)
   - Technical debt calculations
   - Business impact assessments

## 🔧 Troubleshooting

### ✅ Solved Issues

**Tree-sitter compilation errors**: Fixed by removing complex dependencies that require C++ compilation. The MVP now uses Python's built-in AST for code analysis.

**Pydantic BaseSettings import error**: Fixed by adding `pydantic-settings` package and updating imports.

**Python multipart error**: Fixed by adding `python-multipart` dependency for file upload support.

### Common Issues

1. **Backend won't start**:
   - Check if Python virtual environment is activated: `source venv/bin/activate`
   - Verify all dependencies are installed: `pip install -r backend/requirements.txt`
   - Check if port 8000 is available: `lsof -i :8000`
   - Test import: `cd backend && python -c "import main; print('OK')"`

2. **Frontend won't start**:
   - Verify Node.js dependencies: `cd frontend && npm install`
   - Check if port 3000 is available: `lsof -i :3000`
   - Clear npm cache: `npm cache clean --force`
   - Try: `cd frontend && npm start`

3. **API Key Issues**:
   - Ensure `.env` file exists and contains valid API keys
   - Check API key permissions and quotas
   - Verify the correct LLM provider is selected
   - Test with: `curl -H "Authorization: Bearer YOUR_KEY" https://api.openai.com/v1/models`

4. **File Analysis Errors**:
   - Ensure repository paths are absolute
   - Check file permissions (read access required)
   - Verify supported file types (.py, .js, .ts, etc.)
   - Test with a simple Python file first

### Debug Mode

Enable debug mode for detailed logging:

```bash
# In .env file
DEBUG=true
LOG_LEVEL=DEBUG
```

## 🚀 Next Steps

### Immediate Improvements
- [ ] Add user authentication and session management
- [ ] Implement file upload for repository archives
- [ ] Add more programming language support
- [ ] Create CI/CD pipeline integration
- [ ] Add comprehensive test coverage

### Advanced Features
- [ ] Real-time collaboration features
- [ ] Integration with popular IDEs (VS Code, IntelliJ)
- [ ] Advanced metrics and trend analysis
- [ ] Custom refactoring rules engine
- [ ] Enterprise deployment options

## 📚 Documentation

- **API Documentation**: `docs/API_DOCUMENTATION.md`
- **Architecture Overview**: `README.md`
- **Project Structure**: See directory tree in README

## 🎉 Success!

You now have a fully functional Intelligent Refactoring Assistant MVP that demonstrates:

- **AI-powered code analysis** with repository-wide understanding
- **Intelligent refactoring suggestions** with confidence scoring
- **Technical debt quantification** with business impact
- **Modern web interface** for easy interaction
- **Extensible architecture** for future enhancements

The MVP successfully addresses the core requirements from the project document and provides a solid foundation for further development.

**Happy refactoring! 🔧✨**
