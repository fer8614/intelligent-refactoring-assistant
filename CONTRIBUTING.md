# Contributing to Intelligent Refactoring Assistant

First off, thank you for considering contributing to the Intelligent Refactoring Assistant! 🎉

## 📋 Table of Contents

- [Code of Conduct](#code-of-conduct)
- [How Can I Contribute?](#how-can-i-contribute)
- [Development Setup](#development-setup)
- [Pull Request Process](#pull-request-process)
- [Coding Standards](#coding-standards)
- [Commit Message Guidelines](#commit-message-guidelines)

## Code of Conduct

This project and everyone participating in it is governed by our commitment to providing a welcoming and inspiring community for all. Please be respectful and constructive in your interactions.

## How Can I Contribute?

### 🐛 Reporting Bugs

Before creating bug reports, please check existing issues to avoid duplicates. When you create a bug report, include as many details as possible:

- **Use a clear and descriptive title**
- **Describe the exact steps to reproduce the problem**
- **Provide specific examples** (code snippets, screenshots)
- **Describe the behavior you observed and what you expected**
- **Include your environment details** (OS, Python version, Node.js version)

### 💡 Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues. When creating an enhancement suggestion:

- **Use a clear and descriptive title**
- **Provide a detailed description of the suggested enhancement**
- **Explain why this enhancement would be useful**
- **List any similar features in other tools** (if applicable)

### 🔧 Pull Requests

1. Fork the repository
2. Create a new branch from `main` (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Add tests if applicable
5. Ensure all tests pass
6. Commit your changes (see [Commit Message Guidelines](#commit-message-guidelines))
7. Push to your fork (`git push origin feature/amazing-feature`)
8. Open a Pull Request

## Development Setup

### Prerequisites

- Python 3.9+
- Node.js 16+
- Git

### Setup Steps

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/intelligent-refactoring-assistant.git
cd intelligent-refactoring-assistant

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install backend dependencies
cd backend
pip install -r requirements.txt
cd ..

# Install frontend dependencies
cd frontend
npm install
cd ..

# Copy environment variables
cp .env.example .env
# Edit .env with your API keys or use DEFAULT_LLM_PROVIDER=mock for testing

# Run backend tests
cd backend
pytest
cd ..

# Start development servers
# Terminal 1: Backend
cd backend && python main.py

# Terminal 2: Frontend
cd frontend && npm start
```

## Pull Request Process

1. **Update documentation** - If you change functionality, update the relevant documentation
2. **Add tests** - New features should include tests
3. **Follow coding standards** - Ensure your code follows our style guidelines
4. **Update CHANGELOG** - Add a note about your changes
5. **One feature per PR** - Keep pull requests focused on a single feature or fix
6. **Pass CI checks** - Ensure all automated tests pass

### PR Review Process

- At least one maintainer review is required
- All CI checks must pass
- Code must follow project standards
- Documentation must be updated if needed

## Coding Standards

### Python (Backend)

- Follow [PEP 8](https://pep8.org/) style guide
- Use type hints where applicable
- Write docstrings for all public functions and classes
- Maximum line length: 100 characters
- Use meaningful variable and function names

```python
# Good
def analyze_repository(repo_path: Path) -> AnalysisResult:
    """
    Analyze a repository for refactoring opportunities.
    
    Args:
        repo_path: Path to the repository root
        
    Returns:
        AnalysisResult containing suggestions and metrics
    """
    pass

# Bad
def analyze(p):
    pass
```

### TypeScript/React (Frontend)

- Follow [Airbnb JavaScript Style Guide](https://github.com/airbnb/javascript)
- Use functional components with hooks
- Use TypeScript for type safety
- Write meaningful component and variable names
- Keep components small and focused

```typescript
// Good
interface AnalysisResultProps {
  result: AnalysisResult;
  onApply: (suggestionId: string) => void;
}

const AnalysisResultCard: React.FC<AnalysisResultProps> = ({ result, onApply }) => {
  // Component implementation
};

// Bad
const Card = (props: any) => {
  // Component implementation
};
```

### Testing

- Write unit tests for new features
- Maintain or improve code coverage
- Test edge cases and error conditions
- Use descriptive test names

```python
# Good
def test_analyze_repository_with_invalid_path_raises_error():
    with pytest.raises(ValueError):
        analyzer.analyze_repository("/invalid/path")

# Bad
def test_error():
    pass
```

## Commit Message Guidelines

We follow the [Conventional Commits](https://www.conventionalcommits.org/) specification:

### Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types

- **feat**: A new feature
- **fix**: A bug fix
- **docs**: Documentation only changes
- **style**: Code style changes (formatting, missing semicolons, etc.)
- **refactor**: Code change that neither fixes a bug nor adds a feature
- **perf**: Performance improvements
- **test**: Adding or updating tests
- **chore**: Changes to build process or auxiliary tools

### Examples

```
feat(analyzer): add support for Java code analysis

Implement Java file parsing and analysis using tree-sitter.
Includes detection of long methods and complex classes.

Closes #123
```

```
fix(api): handle empty repository path gracefully

Previously would crash with unhandled exception.
Now returns appropriate error message.
```

```
docs(readme): update installation instructions

Add troubleshooting section for common setup issues.
```

## Questions?

Feel free to open an issue with the `question` label if you have any questions about contributing!

## Recognition

Contributors will be recognized in our README and release notes. Thank you for making this project better! 🙏
