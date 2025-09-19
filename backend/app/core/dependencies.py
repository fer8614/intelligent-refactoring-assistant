"""
Dependency injection for the application
"""

from ..services.repository_analyzer import RepositoryAnalyzer
from ..services.refactoring_engine import RefactoringEngine
from ..services.technical_debt_calculator import TechnicalDebtCalculator

def get_repository_analyzer() -> RepositoryAnalyzer:
    return RepositoryAnalyzer()

def get_refactoring_engine() -> RefactoringEngine:
    return RefactoringEngine()

def get_technical_debt_calculator() -> TechnicalDebtCalculator:
    return TechnicalDebtCalculator()
