"""
Repository Analyzer Service for the Intelligent Refactoring Assistant
Handles repository-wide code analysis, indexing, and technical debt calculation
"""

import os
import asyncio
import hashlib
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
import logging
from datetime import datetime
import ast
import re

try:
    import tree_sitter
    from tree_sitter import Language, Parser
except ImportError:
    tree_sitter = None

import git
from ..core.config import settings
from ..models.schemas import (
    RepositoryAnalysisResponse, CodeIssue, RefactoringSuggestion,
    TechnicalDebtReport, TechnicalDebtItem, CodeQualityMetrics,
    FileAnalysis, Priority, RefactoringType
)

logger = logging.getLogger(__name__)


class CodeAnalyzer:
    """Analyzes individual code files for issues and metrics"""
    
    def __init__(self):
        self.supported_extensions = settings.SUPPORTED_EXTENSIONS
    
    def analyze_python_file(self, file_path: str, content: str) -> Tuple[List[CodeIssue], CodeQualityMetrics]:
        """Analyze a Python file for code issues and metrics"""
        issues = []
        
        try:
            tree = ast.parse(content)
            
            # Analyze AST for various issues
            issues.extend(self._check_complexity(tree, file_path))
            issues.extend(self._check_code_smells(tree, file_path, content))
            issues.extend(self._check_naming_conventions(tree, file_path))
            
            # Calculate metrics
            metrics = self._calculate_python_metrics(tree, content)
            
        except SyntaxError as e:
            issues.append(CodeIssue(
                id=f"syntax_{hashlib.md5(file_path.encode()).hexdigest()[:8]}",
                type="syntax_error",
                severity=Priority.CRITICAL,
                message=f"Syntax error: {str(e)}",
                file_path=file_path,
                line_number=e.lineno or 1,
                column_number=e.offset
            ))
            metrics = CodeQualityMetrics(
                cyclomatic_complexity=0,
                lines_of_code=len(content.splitlines()),
                code_duplication_percentage=0,
                maintainability_index=0,
                technical_debt_ratio=1.0,
                code_smells_count=len(issues),
                bugs_count=0,
                vulnerabilities_count=0
            )
        
        return issues, metrics
    
    def _check_complexity(self, tree: ast.AST, file_path: str) -> List[CodeIssue]:
        """Check for high complexity functions and methods"""
        issues = []
        
        class ComplexityVisitor(ast.NodeVisitor):
            def visit_FunctionDef(self, node):
                complexity = self._calculate_cyclomatic_complexity(node)
                if complexity > 10:  # Threshold for high complexity
                    issues.append(CodeIssue(
                        id=f"complexity_{node.name}_{node.lineno}",
                        type="high_complexity",
                        severity=Priority.HIGH if complexity > 15 else Priority.MEDIUM,
                        message=f"Function '{node.name}' has high cyclomatic complexity ({complexity})",
                        file_path=file_path,
                        line_number=node.lineno,
                        suggestion=f"Consider breaking down this function into smaller, more focused functions"
                    ))
                self.generic_visit(node)
            
            def _calculate_cyclomatic_complexity(self, node):
                """Calculate cyclomatic complexity for a function"""
                complexity = 1  # Base complexity
                
                for child in ast.walk(node):
                    if isinstance(child, (ast.If, ast.While, ast.For, ast.AsyncFor)):
                        complexity += 1
                    elif isinstance(child, ast.ExceptHandler):
                        complexity += 1
                    elif isinstance(child, ast.BoolOp):
                        complexity += len(child.values) - 1
                
                return complexity
        
        visitor = ComplexityVisitor()
        visitor.visit(tree)
        return issues
    
    def _check_code_smells(self, tree: ast.AST, file_path: str, content: str) -> List[CodeIssue]:
        """Check for various code smells"""
        issues = []
        lines = content.splitlines()
        
        class CodeSmellVisitor(ast.NodeVisitor):
            def visit_FunctionDef(self, node):
                # Long function
                if len(node.body) > 20:
                    issues.append(CodeIssue(
                        id=f"long_function_{node.name}_{node.lineno}",
                        type="long_function",
                        severity=Priority.MEDIUM,
                        message=f"Function '{node.name}' is too long ({len(node.body)} statements)",
                        file_path=file_path,
                        line_number=node.lineno,
                        suggestion="Consider extracting some logic into separate functions"
                    ))
                
                # Too many parameters
                if len(node.args.args) > 5:
                    issues.append(CodeIssue(
                        id=f"many_params_{node.name}_{node.lineno}",
                        type="too_many_parameters",
                        severity=Priority.MEDIUM,
                        message=f"Function '{node.name}' has too many parameters ({len(node.args.args)})",
                        file_path=file_path,
                        line_number=node.lineno,
                        suggestion="Consider using a configuration object or breaking down the function"
                    ))
                
                self.generic_visit(node)
            
            def visit_ClassDef(self, node):
                # Large class
                method_count = sum(1 for n in node.body if isinstance(n, ast.FunctionDef))
                if method_count > 15:
                    issues.append(CodeIssue(
                        id=f"large_class_{node.name}_{node.lineno}",
                        type="large_class",
                        severity=Priority.MEDIUM,
                        message=f"Class '{node.name}' has too many methods ({method_count})",
                        file_path=file_path,
                        line_number=node.lineno,
                        suggestion="Consider splitting this class into smaller, more focused classes"
                    ))
                
                self.generic_visit(node)
        
        # Check for long lines
        for i, line in enumerate(lines, 1):
            if len(line) > 120:
                issues.append(CodeIssue(
                    id=f"long_line_{i}",
                    type="long_line",
                    severity=Priority.LOW,
                    message=f"Line is too long ({len(line)} characters)",
                    file_path=file_path,
                    line_number=i,
                    suggestion="Break this line into multiple lines for better readability"
                ))
        
        # Check for magic numbers
        magic_number_pattern = r'\b(?<![\w.])\d{2,}\b(?![\w.])'
        for i, line in enumerate(lines, 1):
            if re.search(magic_number_pattern, line) and not line.strip().startswith('#'):
                issues.append(CodeIssue(
                    id=f"magic_number_{i}",
                    type="magic_number",
                    severity=Priority.LOW,
                    message="Magic number found - consider using a named constant",
                    file_path=file_path,
                    line_number=i,
                    suggestion="Replace magic numbers with named constants"
                ))
        
        visitor = CodeSmellVisitor()
        visitor.visit(tree)
        return issues
    
    def _check_naming_conventions(self, tree: ast.AST, file_path: str) -> List[CodeIssue]:
        """Check for naming convention violations"""
        issues = []
        
        class NamingVisitor(ast.NodeVisitor):
            def visit_FunctionDef(self, node):
                # Check snake_case for functions
                if not re.match(r'^[a-z_][a-z0-9_]*$', node.name):
                    issues.append(CodeIssue(
                        id=f"naming_function_{node.name}_{node.lineno}",
                        type="naming_convention",
                        severity=Priority.LOW,
                        message=f"Function '{node.name}' should use snake_case naming",
                        file_path=file_path,
                        line_number=node.lineno,
                        suggestion="Use snake_case for function names (e.g., my_function)"
                    ))
                self.generic_visit(node)
            
            def visit_ClassDef(self, node):
                # Check PascalCase for classes
                if not re.match(r'^[A-Z][a-zA-Z0-9]*$', node.name):
                    issues.append(CodeIssue(
                        id=f"naming_class_{node.name}_{node.lineno}",
                        type="naming_convention",
                        severity=Priority.LOW,
                        message=f"Class '{node.name}' should use PascalCase naming",
                        file_path=file_path,
                        line_number=node.lineno,
                        suggestion="Use PascalCase for class names (e.g., MyClass)"
                    ))
                self.generic_visit(node)
        
        visitor = NamingVisitor()
        visitor.visit(tree)
        return issues
    
    def _calculate_python_metrics(self, tree: ast.AST, content: str) -> CodeQualityMetrics:
        """Calculate code quality metrics for Python code"""
        lines = content.splitlines()
        loc = len([line for line in lines if line.strip() and not line.strip().startswith('#')])
        
        # Calculate average complexity
        complexities = []
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                complexity = self._calculate_function_complexity(node)
                complexities.append(complexity)
        
        avg_complexity = sum(complexities) / len(complexities) if complexities else 1
        
        # Simple maintainability index calculation
        maintainability_index = max(0, 171 - 5.2 * avg_complexity - 0.23 * loc)
        
        return CodeQualityMetrics(
            cyclomatic_complexity=avg_complexity,
            lines_of_code=loc,
            code_duplication_percentage=0,  # Would need more sophisticated analysis
            maintainability_index=maintainability_index,
            technical_debt_ratio=max(0, (100 - maintainability_index) / 100),
            code_smells_count=0,  # Calculated separately
            bugs_count=0,
            vulnerabilities_count=0
        )
    
    def _calculate_function_complexity(self, node: ast.FunctionDef) -> int:
        """Calculate cyclomatic complexity for a function"""
        complexity = 1
        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.While, ast.For, ast.AsyncFor)):
                complexity += 1
            elif isinstance(child, ast.ExceptHandler):
                complexity += 1
        return complexity


class RepositoryAnalyzer:
    """Main repository analyzer service"""
    
    def __init__(self):
        self.code_analyzer = CodeAnalyzer()
        self.ignore_patterns = settings.IGNORE_PATTERNS
    
    async def analyze_repository(
        self,
        repository_path: str,
        include_metrics: bool = True,
        depth: str = "medium"
    ) -> RepositoryAnalysisResponse:
        """Analyze a complete repository"""
        logger.info(f"Starting repository analysis: {repository_path}")
        
        if not os.path.exists(repository_path):
            raise FileNotFoundError(f"Repository path not found: {repository_path}")
        
        # Get all files to analyze
        files_to_analyze = self._get_files_to_analyze(repository_path)
        logger.info(f"Found {len(files_to_analyze)} files to analyze")
        
        # Analyze files
        all_issues = []
        all_suggestions = []
        file_analyses = []
        
        for file_path in files_to_analyze:
            try:
                issues, suggestions, analysis = await self._analyze_file(file_path)
                all_issues.extend(issues)
                all_suggestions.extend(suggestions)
                file_analyses.append(analysis)
            except Exception as e:
                logger.warning(f"Failed to analyze {file_path}: {e}")
        
        # Calculate overall metrics
        overall_metrics = self._calculate_overall_metrics(file_analyses)
        
        # Generate technical debt report
        debt_report = await self._generate_technical_debt_report(all_issues, repository_path)
        
        # Generate summary
        summary = self._generate_analysis_summary(all_issues, all_suggestions, overall_metrics)
        
        return RepositoryAnalysisResponse(
            repository_path=repository_path,
            analysis_timestamp=datetime.now(),
            total_files_analyzed=len(files_to_analyze),
            issues_found=all_issues,
            refactoring_suggestions=all_suggestions,
            code_quality_metrics=overall_metrics,
            technical_debt_report=debt_report,
            summary=summary
        )
    
    def _get_files_to_analyze(self, repository_path: str) -> List[str]:
        """Get list of files to analyze in the repository"""
        files = []
        
        for root, dirs, filenames in os.walk(repository_path):
            # Skip ignored directories
            dirs[:] = [d for d in dirs if not any(pattern in d for pattern in self.ignore_patterns)]
            
            for filename in filenames:
                file_path = os.path.join(root, filename)
                
                # Check file extension
                if any(filename.endswith(ext) for ext in settings.SUPPORTED_EXTENSIONS):
                    # Check file size
                    if os.path.getsize(file_path) <= settings.MAX_FILE_SIZE:
                        files.append(file_path)
        
        return files
    
    async def _analyze_file(self, file_path: str) -> Tuple[List[CodeIssue], List[RefactoringSuggestion], FileAnalysis]:
        """Analyze a single file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except UnicodeDecodeError:
            # Try with different encoding
            with open(file_path, 'r', encoding='latin-1') as f:
                content = f.read()
        
        issues = []
        suggestions = []
        
        # Determine file language
        language = self._detect_language(file_path)
        
        # Analyze based on language
        if language == "python":
            file_issues, metrics = self.code_analyzer.analyze_python_file(file_path, content)
            issues.extend(file_issues)
            
            # Generate basic refactoring suggestions
            suggestions.extend(self._generate_basic_suggestions(file_path, content, file_issues))
        
        # Create file analysis
        analysis = FileAnalysis(
            file_path=file_path,
            language=language,
            lines_of_code=len(content.splitlines()),
            complexity_score=len(issues),  # Simplified complexity score
            issues=issues,
            suggestions=suggestions
        )
        
        return issues, suggestions, analysis
    
    def _detect_language(self, file_path: str) -> str:
        """Detect programming language from file extension"""
        extension = Path(file_path).suffix.lower()
        
        language_map = {
            '.py': 'python',
            '.js': 'javascript',
            '.ts': 'typescript',
            '.jsx': 'javascript',
            '.tsx': 'typescript',
            '.java': 'java',
            '.cpp': 'cpp',
            '.c': 'c',
            '.h': 'c',
            '.cs': 'csharp',
            '.go': 'go',
            '.rs': 'rust',
            '.php': 'php',
            '.rb': 'ruby',
            '.swift': 'swift',
            '.kt': 'kotlin',
            '.scala': 'scala'
        }
        
        return language_map.get(extension, 'unknown')
    
    def _generate_basic_suggestions(self, file_path: str, content: str, issues: List[CodeIssue]) -> List[RefactoringSuggestion]:
        """Generate basic refactoring suggestions based on issues found"""
        suggestions = []
        
        for issue in issues:
            if issue.type == "high_complexity":
                suggestions.append(RefactoringSuggestion(
                    id=f"refactor_{issue.id}",
                    type=RefactoringType.EXTRACT_METHOD,
                    title=f"Extract method to reduce complexity",
                    description=f"Break down complex function into smaller methods",
                    file_path=file_path,
                    line_start=issue.line_number,
                    line_end=issue.line_number + 10,  # Estimate
                    original_code="# Complex function code",
                    suggested_code="# Refactored code with extracted methods",
                    explanation="Reducing complexity improves readability and maintainability",
                    confidence=0.8,
                    estimated_impact="High - Improves code maintainability",
                    estimated_effort="2-4 hours",
                    priority=Priority.HIGH
                ))
            
            elif issue.type == "magic_number":
                suggestions.append(RefactoringSuggestion(
                    id=f"refactor_{issue.id}",
                    type=RefactoringType.REPLACE_MAGIC_NUMBER,
                    title="Replace magic number with named constant",
                    description="Replace hardcoded number with a descriptive constant",
                    file_path=file_path,
                    line_start=issue.line_number,
                    line_end=issue.line_number,
                    original_code="# Line with magic number",
                    suggested_code="# Line with named constant",
                    explanation="Named constants improve code readability and maintainability",
                    confidence=0.9,
                    estimated_impact="Low - Improves code clarity",
                    estimated_effort="15 minutes",
                    priority=Priority.LOW
                ))
        
        return suggestions
    
    def _calculate_overall_metrics(self, file_analyses: List[FileAnalysis]) -> CodeQualityMetrics:
        """Calculate overall repository metrics"""
        if not file_analyses:
            return CodeQualityMetrics(
                cyclomatic_complexity=0,
                lines_of_code=0,
                code_duplication_percentage=0,
                maintainability_index=100,
                technical_debt_ratio=0,
                code_smells_count=0,
                bugs_count=0,
                vulnerabilities_count=0
            )
        
        total_loc = sum(analysis.lines_of_code for analysis in file_analyses)
        avg_complexity = sum(analysis.complexity_score for analysis in file_analyses) / len(file_analyses)
        total_issues = sum(len(analysis.issues) for analysis in file_analyses)
        
        # Calculate maintainability index
        maintainability_index = max(0, 100 - (avg_complexity * 2) - (total_issues / len(file_analyses)))
        
        return CodeQualityMetrics(
            cyclomatic_complexity=avg_complexity,
            lines_of_code=total_loc,
            code_duplication_percentage=0,  # Would need sophisticated analysis
            maintainability_index=maintainability_index,
            technical_debt_ratio=(100 - maintainability_index) / 100,
            code_smells_count=total_issues,
            bugs_count=0,
            vulnerabilities_count=0
        )
    
    async def _generate_technical_debt_report(self, issues: List[CodeIssue], repository_path: str) -> TechnicalDebtReport:
        """Generate technical debt report"""
        debt_items = []
        
        # Convert issues to debt items
        for issue in issues:
            effort_hours = self._estimate_effort_hours(issue.type)
            
            debt_item = TechnicalDebtItem(
                id=issue.id,
                title=issue.message,
                description=issue.suggestion or "No specific solution provided",
                file_path=issue.file_path,
                debt_type=issue.type,
                severity=issue.severity,
                estimated_cost=effort_hours,
                business_impact=self._get_business_impact(issue.severity),
                suggested_solution=issue.suggestion or "Review and refactor the code"
            )
            debt_items.append(debt_item)
        
        # Calculate totals
        total_hours = sum(item.estimated_cost for item in debt_items)
        total_cost = total_hours * 100  # Assume $100/hour
        
        # Group by category
        debt_by_category = {}
        for item in debt_items:
            category = item.debt_type
            debt_by_category[category] = debt_by_category.get(category, 0) + item.estimated_cost
        
        recommendations = self._generate_recommendations(debt_items)
        
        return TechnicalDebtReport(
            total_debt_hours=total_hours,
            total_debt_cost=total_cost,
            debt_items=debt_items,
            debt_by_category=debt_by_category,
            recommendations=recommendations
        )
    
    def _estimate_effort_hours(self, issue_type: str) -> float:
        """Estimate effort hours for different issue types"""
        effort_map = {
            "high_complexity": 4.0,
            "long_function": 2.0,
            "too_many_parameters": 1.5,
            "large_class": 6.0,
            "magic_number": 0.25,
            "long_line": 0.1,
            "naming_convention": 0.5,
            "syntax_error": 1.0
        }
        return effort_map.get(issue_type, 1.0)
    
    def _get_business_impact(self, severity: Priority) -> str:
        """Get business impact description based on severity"""
        impact_map = {
            Priority.CRITICAL: "High risk of production failures and security vulnerabilities",
            Priority.HIGH: "Significant impact on development velocity and maintainability",
            Priority.MEDIUM: "Moderate impact on code quality and team productivity",
            Priority.LOW: "Minor impact on code readability and consistency"
        }
        return impact_map.get(severity, "Unknown impact")
    
    def _generate_recommendations(self, debt_items: List[TechnicalDebtItem]) -> List[str]:
        """Generate recommendations based on technical debt analysis"""
        recommendations = []
        
        # Analyze debt by severity
        critical_items = [item for item in debt_items if item.severity == Priority.CRITICAL]
        high_items = [item for item in debt_items if item.severity == Priority.HIGH]
        
        if critical_items:
            recommendations.append(f"Address {len(critical_items)} critical issues immediately to prevent production risks")
        
        if high_items:
            recommendations.append(f"Plan to resolve {len(high_items)} high-priority issues in the next sprint")
        
        # Analyze debt by type
        debt_by_type = {}
        for item in debt_items:
            debt_by_type[item.debt_type] = debt_by_type.get(item.debt_type, 0) + 1
        
        if debt_by_type.get("high_complexity", 0) > 5:
            recommendations.append("Consider implementing code review guidelines to prevent complex functions")
        
        if debt_by_type.get("naming_convention", 0) > 10:
            recommendations.append("Set up automated linting to enforce naming conventions")
        
        recommendations.append("Allocate 20% of development time for technical debt reduction")
        recommendations.append("Implement automated code quality checks in CI/CD pipeline")
        
        return recommendations
    
    def _generate_analysis_summary(self, issues: List[CodeIssue], suggestions: List[RefactoringSuggestion], metrics: CodeQualityMetrics) -> str:
        """Generate analysis summary"""
        critical_issues = len([i for i in issues if i.severity == Priority.CRITICAL])
        high_issues = len([i for i in issues if i.severity == Priority.HIGH])
        
        summary = f"""
Repository Analysis Summary:
- Total Issues Found: {len(issues)}
- Critical Issues: {critical_issues}
- High Priority Issues: {high_issues}
- Refactoring Suggestions: {len(suggestions)}
- Lines of Code: {metrics.lines_of_code:,}
- Maintainability Index: {metrics.maintainability_index:.1f}/100
- Technical Debt Ratio: {metrics.technical_debt_ratio:.2%}

Recommendation: {"Immediate attention required" if critical_issues > 0 else "Focus on high-priority improvements" if high_issues > 5 else "Maintain current quality standards"}
        """.strip()
        
        return summary
    
    async def calculate_technical_debt(self, repository_path: str) -> TechnicalDebtReport:
        """Calculate technical debt for a repository"""
        analysis = await self.analyze_repository(repository_path, include_metrics=True)
        return analysis.technical_debt_report
    
    async def calculate_code_quality(self, repository_path: str) -> CodeQualityMetrics:
        """Calculate code quality metrics for a repository"""
        analysis = await self.analyze_repository(repository_path, include_metrics=True)
        return analysis.code_quality_metrics
    
    async def process_uploaded_repository(self, content: bytes, filename: str) -> Dict[str, Any]:
        """Process an uploaded repository archive"""
        # This would handle ZIP/TAR extraction and analysis
        # For now, return a placeholder response
        return {
            "message": "Repository upload processing not yet implemented",
            "filename": filename,
            "size": len(content)
        }
