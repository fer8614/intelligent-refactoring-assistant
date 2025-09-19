"""
Technical Debt Calculator Service
Calculates and analyzes technical debt in code repositories
"""

import ast
import os
import re
from typing import Dict, List, Any, Optional
from pathlib import Path
import logging
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)

@dataclass
class DebtItem:
    file_path: str
    line_number: int
    debt_type: str
    severity: str
    description: str
    estimated_hours: float
    estimated_cost: float
    category: str

class TechnicalDebtCalculator:
    """Calculates technical debt metrics for code repositories"""
    
    def __init__(self):
        self.debt_items: List[DebtItem] = []
        self.hourly_rate = 75.0  # Default hourly rate for cost calculation
        
    def calculate_technical_debt(self, repository_path: str) -> Dict[str, Any]:
        """Calculate technical debt for the entire repository"""
        logger.info(f"Calculating technical debt for repository: {repository_path}")
        
        self.debt_items.clear()
        
        # Find all source files
        source_files = self._find_source_files(repository_path)
        
        # Analyze each file for technical debt
        for file_path in source_files:
            try:
                self._analyze_file_debt(file_path)
            except Exception as e:
                logger.warning(f"Failed to analyze debt in {file_path}: {e}")
        
        # Calculate metrics
        total_debt_hours = sum(item.estimated_hours for item in self.debt_items)
        total_debt_cost = total_debt_hours * self.hourly_rate
        
        # Group by category
        debt_by_category = {}
        for item in self.debt_items:
            if item.category not in debt_by_category:
                debt_by_category[item.category] = 0
            debt_by_category[item.category] += item.estimated_hours
        
        # Generate recommendations
        recommendations = self._generate_recommendations()
        
        return {
            'total_debt_hours': total_debt_hours,
            'total_debt_cost': total_debt_cost,
            'debt_items': [self._debt_item_to_dict(item) for item in self.debt_items],
            'debt_by_category': debt_by_category,
            'debt_trend': self._calculate_debt_trend(),
            'recommendations': recommendations,
            'analysis_timestamp': datetime.utcnow().isoformat(),
            'files_analyzed': len(source_files),
            'debt_density': total_debt_hours / max(len(source_files), 1)
        }
    
    def _find_source_files(self, repository_path: str) -> List[Path]:
        """Find all source code files in the repository"""
        source_files = []
        repository_path = Path(repository_path)
        
        # Supported file extensions
        supported_extensions = {'.py', '.js', '.ts', '.jsx', '.tsx', '.java', '.cpp', '.c', '.cs', '.go', '.rs', '.php', '.rb'}
        
        # Directories to exclude
        exclude_dirs = {
            'node_modules', '.git', '__pycache__', '.pytest_cache',
            'venv', 'env', '.env', 'dist', 'build', 'target',
            '.vscode', '.idea', 'coverage', '.coverage'
        }
        
        for root, dirs, files in os.walk(repository_path):
            # Remove excluded directories
            dirs[:] = [d for d in dirs if d not in exclude_dirs]
            
            for file in files:
                file_path = Path(root) / file
                if file_path.suffix in supported_extensions:
                    source_files.append(file_path)
        
        return source_files
    
    def _analyze_file_debt(self, file_path: Path):
        """Analyze a single file for technical debt"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            logger.warning(f"Could not read file {file_path}: {e}")
            return
        
        if file_path.suffix == '.py':
            self._analyze_python_debt(file_path, content)
        else:
            self._analyze_generic_debt(file_path, content)
    
    def _analyze_python_debt(self, file_path: Path, content: str):
        """Analyze Python file for technical debt"""
        lines = content.split('\n')
        
        try:
            tree = ast.parse(content)
        except SyntaxError:
            # If we can't parse, still do basic analysis
            self._analyze_generic_debt(file_path, content)
            return
        
        class DebtVisitor(ast.NodeVisitor):
            def __init__(self, calculator, file_path, lines):
                self.calculator = calculator
                self.file_path = file_path
                self.lines = lines
            
            def visit_FunctionDef(self, node):
                # Check for long functions
                if len(node.body) > 20:
                    self.calculator._add_debt_item(
                        str(self.file_path), node.lineno, 'long_function', 'medium',
                        f"Function '{node.name}' is too long ({len(node.body)} lines)",
                        2.0, 'maintainability'
                    )
                
                # Check for high cyclomatic complexity
                complexity = self._calculate_complexity(node)
                if complexity > 10:
                    self.calculator._add_debt_item(
                        str(self.file_path), node.lineno, 'high_complexity', 'high',
                        f"Function '{node.name}' has high cyclomatic complexity ({complexity})",
                        3.0, 'maintainability'
                    )
                
                # Check for missing docstrings
                if not ast.get_docstring(node):
                    self.calculator._add_debt_item(
                        str(self.file_path), node.lineno, 'missing_docstring', 'low',
                        f"Function '{node.name}' lacks documentation",
                        0.5, 'documentation'
                    )
                
                self.generic_visit(node)
            
            def visit_ClassDef(self, node):
                # Check for large classes
                method_count = sum(1 for n in node.body if isinstance(n, ast.FunctionDef))
                if method_count > 15:
                    self.calculator._add_debt_item(
                        str(self.file_path), node.lineno, 'large_class', 'high',
                        f"Class '{node.name}' has too many methods ({method_count})",
                        4.0, 'design'
                    )
                
                # Check for missing docstrings
                if not ast.get_docstring(node):
                    self.calculator._add_debt_item(
                        str(self.file_path), node.lineno, 'missing_docstring', 'low',
                        f"Class '{node.name}' lacks documentation",
                        0.5, 'documentation'
                    )
                
                self.generic_visit(node)
            
            def _calculate_complexity(self, node):
                complexity = 1
                for child in ast.walk(node):
                    if isinstance(child, (ast.If, ast.For, ast.While, ast.ExceptHandler)):
                        complexity += 1
                return complexity
        
        visitor = DebtVisitor(self, file_path, lines)
        visitor.visit(tree)
        
        # Additional line-by-line analysis
        self._analyze_generic_debt(file_path, content)
    
    def _analyze_generic_debt(self, file_path: Path, content: str):
        """Analyze any file for generic technical debt patterns"""
        lines = content.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            line = line.strip()
            
            # Check for TODO/FIXME comments
            if re.search(r'\b(TODO|FIXME|HACK|XXX)\b', line, re.IGNORECASE):
                self._add_debt_item(
                    str(file_path), line_num, 'todo_comment', 'low',
                    f"TODO/FIXME comment: {line[:50]}...",
                    0.25, 'maintenance'
                )
            
            # Check for magic numbers
            if re.search(r'\b\d{2,}\b', line) and not re.search(r'(version|port|year|date)', line, re.IGNORECASE):
                self._add_debt_item(
                    str(file_path), line_num, 'magic_number', 'low',
                    "Magic number found - consider using named constants",
                    0.5, 'maintainability'
                )
            
            # Check for long lines
            if len(line) > 120:
                self._add_debt_item(
                    str(file_path), line_num, 'long_line', 'low',
                    f"Line too long ({len(line)} characters)",
                    0.1, 'readability'
                )
            
            # Check for code duplication patterns
            if re.search(r'(copy|duplicate|same as)', line, re.IGNORECASE):
                self._add_debt_item(
                    str(file_path), line_num, 'potential_duplication', 'medium',
                    "Potential code duplication indicated by comment",
                    1.5, 'maintainability'
                )
    
    def _add_debt_item(self, file_path: str, line_number: int, debt_type: str, 
                      severity: str, description: str, hours: float, category: str):
        """Add a technical debt item"""
        cost = hours * self.hourly_rate
        
        debt_item = DebtItem(
            file_path=file_path,
            line_number=line_number,
            debt_type=debt_type,
            severity=severity,
            description=description,
            estimated_hours=hours,
            estimated_cost=cost,
            category=category
        )
        
        self.debt_items.append(debt_item)
    
    def _debt_item_to_dict(self, item: DebtItem) -> Dict[str, Any]:
        """Convert DebtItem to dictionary"""
        return {
            'file_path': item.file_path,
            'line_number': item.line_number,
            'debt_type': item.debt_type,
            'severity': item.severity,
            'description': item.description,
            'estimated_hours': item.estimated_hours,
            'estimated_cost': item.estimated_cost,
            'category': item.category
        }
    
    def _calculate_debt_trend(self) -> Dict[str, Any]:
        """Calculate debt trend (simplified for MVP)"""
        return {
            'trend': 'stable',
            'change_percentage': 0.0,
            'previous_debt_hours': 0.0,
            'note': 'Trend analysis requires historical data'
        }
    
    def _generate_recommendations(self) -> List[str]:
        """Generate recommendations based on debt analysis"""
        recommendations = []
        
        # Count debt by category
        category_counts = {}
        for item in self.debt_items:
            category_counts[item.category] = category_counts.get(item.category, 0) + 1
        
        # Generate category-specific recommendations
        if category_counts.get('maintainability', 0) > 5:
            recommendations.append(
                "High maintainability debt detected. Consider refactoring long functions and reducing complexity."
            )
        
        if category_counts.get('documentation', 0) > 3:
            recommendations.append(
                "Missing documentation detected. Add docstrings to improve code understanding."
            )
        
        if category_counts.get('design', 0) > 2:
            recommendations.append(
                "Design issues found. Consider applying SOLID principles and design patterns."
            )
        
        if category_counts.get('readability', 0) > 10:
            recommendations.append(
                "Code readability issues detected. Consider code formatting and style improvements."
            )
        
        # General recommendations
        total_items = len(self.debt_items)
        if total_items > 20:
            recommendations.append(
                "High technical debt detected. Prioritize refactoring efforts to improve code quality."
            )
        elif total_items > 10:
            recommendations.append(
                "Moderate technical debt. Regular refactoring sessions recommended."
            )
        else:
            recommendations.append(
                "Low technical debt. Maintain current code quality standards."
            )
        
        return recommendations
    
    def get_debt_summary(self) -> Dict[str, Any]:
        """Get a summary of technical debt"""
        if not self.debt_items:
            return {
                'total_items': 0,
                'total_hours': 0.0,
                'total_cost': 0.0,
                'severity_breakdown': {},
                'category_breakdown': {}
            }
        
        severity_breakdown = {}
        category_breakdown = {}
        
        for item in self.debt_items:
            # Count by severity
            severity_breakdown[item.severity] = severity_breakdown.get(item.severity, 0) + 1
            
            # Sum hours by category
            if item.category not in category_breakdown:
                category_breakdown[item.category] = 0
            category_breakdown[item.category] += item.estimated_hours
        
        return {
            'total_items': len(self.debt_items),
            'total_hours': sum(item.estimated_hours for item in self.debt_items),
            'total_cost': sum(item.estimated_cost for item in self.debt_items),
            'severity_breakdown': severity_breakdown,
            'category_breakdown': category_breakdown
        }
