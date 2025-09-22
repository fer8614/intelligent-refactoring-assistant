"""
File Analyzer Service
Analyzes individual files for refactoring opportunities
"""

import ast
import os
import re
from typing import Dict, List, Any, Optional
from pathlib import Path
import logging
from dataclasses import dataclass, asdict
from datetime import datetime

from .llm_service import LLMService
from .dependency_analyzer import DependencyAnalyzer
from .impact_analyzer import ImpactAnalyzer, RefactoringType, ImpactLevel

logger = logging.getLogger(__name__)

@dataclass
class FileRefactoringSuggestion:
    id: str
    type: str
    title: str
    description: str
    file_path: str
    line_start: int
    line_end: int
    original_code: str
    suggested_code: str
    explanation: str
    confidence: float
    estimated_effort: str
    priority: str
    safety_score: float
    auto_applicable: bool

@dataclass
class FileAnalysisResponse:
    file_path: str
    analysis_timestamp: str
    total_suggestions: int
    safe_suggestions: int
    risky_suggestions: int
    estimated_total_effort: str
    suggestions_by_priority: Dict[str, List[FileRefactoringSuggestion]]
    file_metrics: Dict[str, Any]
    summary: str

class FileAnalyzer:
    """Analyzes individual files for refactoring opportunities"""
    
    def __init__(self):
        self.llm_service = LLMService()
        self.dependency_analyzer = DependencyAnalyzer()
        self.impact_analyzer = ImpactAnalyzer(self.dependency_analyzer)
    
    def analyze_file(self, file_path: str) -> FileAnalysisResponse:
        """Analyze a single file for refactoring opportunities"""
        logger.info(f"Starting file analysis for: {file_path}")
        
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        if not file_path.is_file():
            raise ValueError(f"Path is not a file: {file_path}")
        
        # Analyze the file
        suggestions = self._analyze_file_for_refactoring(file_path)
        
        # Calculate metrics
        total_suggestions = len(suggestions)
        safe_suggestions = sum(1 for s in suggestions if s.auto_applicable)
        risky_suggestions = total_suggestions - safe_suggestions
        
        # Group by priority
        suggestions_by_priority = {
            'critical': [],
            'high': [],
            'medium': [],
            'low': []
        }
        
        for suggestion in suggestions:
            suggestions_by_priority[suggestion.priority].append(asdict(suggestion))
        
        # Calculate effort
        total_effort = sum(float(s.estimated_effort.split()[0]) for s in suggestions if s.estimated_effort.split()[0].replace('.', '').isdigit())
        
        # File metrics
        file_metrics = self._calculate_file_metrics(file_path)
        
        # Generate summary
        summary = f"Found {total_suggestions} refactoring opportunities in this file. {safe_suggestions} can be applied automatically, {risky_suggestions} require manual review."
        
        return FileAnalysisResponse(
            file_path=str(file_path),
            analysis_timestamp=datetime.utcnow().isoformat(),
            total_suggestions=total_suggestions,
            safe_suggestions=safe_suggestions,
            risky_suggestions=risky_suggestions,
            estimated_total_effort=f"{total_effort} hours",
            suggestions_by_priority=suggestions_by_priority,
            file_metrics=file_metrics,
            summary=summary
        )
    
    def _analyze_file_for_refactoring(self, file_path: Path) -> List[FileRefactoringSuggestion]:
        """Analyze a single file for refactoring opportunities"""
        suggestions = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            logger.info(f"Analyzing file {file_path} with {len(content)} characters")
            
            if file_path.suffix == '.py':
                suggestions.extend(self._analyze_python_file(file_path, content))
            elif file_path.suffix in {'.js', '.ts', '.jsx', '.tsx'}:
                suggestions.extend(self._analyze_javascript_file(file_path, content))
            elif file_path.suffix == '.java':
                suggestions.extend(self._analyze_java_file(file_path, content))
            
            logger.info(f"Found {len(suggestions)} suggestions for {file_path}")
            
        except Exception as e:
            logger.error(f"Error analyzing file {file_path}: {e}")
        
        return suggestions
    
    def _analyze_python_file(self, file_path: Path, content: str) -> List[FileRefactoringSuggestion]:
        """Analyze Python file for refactoring opportunities"""
        suggestions = []
        
        try:
            tree = ast.parse(content)
            
            class FileRefactoringVisitor(ast.NodeVisitor):
                def __init__(self, analyzer, file_path):
                    self.analyzer = analyzer
                    self.file_path = file_path
                    self.suggestions = []
                
                def visit_FunctionDef(self, node):
                    logger.info(f"Analyzing function '{node.name}' with {len(node.body)} statements")
                    
                    # Check for long functions
                    if len(node.body) > 5:
                        logger.info(f"Function '{node.name}' is long, creating suggestion")
                        suggestion = self._create_extract_method_suggestion(node)
                        if suggestion:
                            self.suggestions.append(suggestion)
                    
                    # Check for complex functions
                    complexity = self._calculate_complexity(node)
                    if complexity > 3:
                        suggestion = self._create_simplify_function_suggestion(node, complexity)
                        if suggestion:
                            self.suggestions.append(suggestion)
                    
                    self.generic_visit(node)
                
                def visit_ClassDef(self, node):
                    # Check for large classes
                    method_count = sum(1 for n in node.body if isinstance(n, ast.FunctionDef))
                    if method_count > 3:
                        suggestion = self._create_split_class_suggestion(node, method_count)
                        if suggestion:
                            self.suggestions.append(suggestion)
                    
                    self.generic_visit(node)
                
                def _calculate_complexity(self, node):
                    complexity = 1
                    for child in ast.walk(node):
                        if isinstance(child, (ast.If, ast.For, ast.While, ast.ExceptHandler)):
                            complexity += 1
                    return complexity
                
                def _create_extract_method_suggestion(self, node):
                    return self.analyzer._create_file_suggestion(
                        "extract_method",
                        f"Extract method from long function '{node.name}'",
                        f"Function '{node.name}' has {len(node.body)} statements. Consider extracting logical blocks into separate methods.",
                        self.file_path,
                        node.lineno,
                        node.lineno + len(node.body),
                        ast.get_source_segment(open(self.file_path).read(), node) or f"def {node.name}(...):\n    # Function body",
                        0.8,
                        "2.0 hours",
                        "medium"
                    )
                
                def _create_simplify_function_suggestion(self, node, complexity):
                    return self.analyzer._create_file_suggestion(
                        "simplify_function",
                        f"Simplify complex function '{node.name}'",
                        f"Function '{node.name}' has cyclomatic complexity of {complexity}. Consider breaking it down into smaller, simpler functions.",
                        self.file_path,
                        node.lineno,
                        node.lineno + len(node.body),
                        ast.get_source_segment(open(self.file_path).read(), node) or f"def {node.name}(...):\n    # Complex function body",
                        0.7,
                        "3.0 hours",
                        "high"
                    )
                
                def _create_split_class_suggestion(self, node, method_count):
                    return self.analyzer._create_file_suggestion(
                        "split_class",
                        f"Split large class '{node.name}'",
                        f"Class '{node.name}' has {method_count} methods. Consider splitting it into smaller, more focused classes.",
                        self.file_path,
                        node.lineno,
                        node.lineno + len(node.body),
                        ast.get_source_segment(open(self.file_path).read(), node) or f"class {node.name}:\n    # Class body",
                        0.6,
                        "4.0 hours",
                        "high"
                    )
            
            visitor = FileRefactoringVisitor(self, file_path)
            visitor.visit(tree)
            suggestions.extend(visitor.suggestions)
            
        except SyntaxError as e:
            logger.warning(f"Syntax error in Python file {file_path}: {e}")
        
        return suggestions
    
    def _analyze_javascript_file(self, file_path: Path, content: str) -> List[FileRefactoringSuggestion]:
        """Analyze JavaScript/TypeScript file for refactoring opportunities"""
        suggestions = []
        lines = content.split('\n')
        
        # Simple pattern-based analysis for JavaScript
        for line_num, line in enumerate(lines, 1):
            line = line.strip()
            
            # Check for long functions (simple heuristic)
            if 'function' in line and '{' in line:
                # Count lines until closing brace (simplified)
                brace_count = 1
                func_lines = 1
                for i in range(line_num, min(line_num + 50, len(lines))):
                    if i < len(lines):
                        func_lines += 1
                        brace_count += lines[i].count('{') - lines[i].count('}')
                        if brace_count == 0:
                            break
                
                if func_lines > 15:
                    suggestion = self._create_file_suggestion(
                        "extract_method",
                        f"Extract method from long function",
                        "Long functions are harder to understand and maintain. Consider extracting logical blocks into separate methods.",
                        file_path,
                        line_num,
                        line_num + func_lines,
                        '\n'.join(lines[line_num-1:line_num+func_lines]),
                        0.7,
                        "2.5 hours",
                        "medium"
                    )
                    if suggestion:
                        suggestions.append(suggestion)
        
        return suggestions
    
    def _analyze_java_file(self, file_path: Path, content: str) -> List[FileRefactoringSuggestion]:
        """Analyze Java file for refactoring opportunities"""
        suggestions = []
        lines = content.split('\n')
        
        # Simple pattern-based analysis for Java
        for line_num, line in enumerate(lines, 1):
            line = line.strip()
            
            # Check for long methods
            if re.search(r'(public|private|protected).*\{', line):
                # Count lines until closing brace (simplified)
                brace_count = 1
                method_lines = 1
                for i in range(line_num, min(line_num + 50, len(lines))):
                    if i < len(lines):
                        method_lines += 1
                        brace_count += lines[i].count('{') - lines[i].count('}')
                        if brace_count == 0:
                            break
                
                if method_lines > 20:
                    suggestion = self._create_file_suggestion(
                        "extract_method",
                        f"Extract method from long Java method",
                        "Long methods are harder to understand and maintain. Consider extracting logical blocks into separate methods.",
                        file_path,
                        line_num,
                        line_num + method_lines,
                        '\n'.join(lines[line_num-1:line_num+method_lines]),
                        0.7,
                        "3.0 hours",
                        "medium"
                    )
                    if suggestion:
                        suggestions.append(suggestion)
        
        return suggestions
    
    def _create_file_suggestion(self, suggestion_type: str, title: str, description: str, 
                               file_path: Path, line_start: int, line_end: int, 
                               original_code: str, confidence: float, effort: str, priority: str) -> FileRefactoringSuggestion:
        """Create a file refactoring suggestion"""
        
        # Generate improved code using LLM
        suggested_code = self._generate_improved_code(original_code, suggestion_type, description)
        
        # Generate explanation
        explanation = self._generate_explanation(suggestion_type, description)
        
        # Determine if auto-applicable
        auto_applicable = confidence > 0.75 and priority in ['low', 'medium']
        
        return FileRefactoringSuggestion(
            id=f"{suggestion_type}_{file_path.stem}_{line_start}",
            type=suggestion_type,
            title=title,
            description=description,
            file_path=str(file_path),
            line_start=line_start,
            line_end=line_end,
            original_code=original_code.strip(),
            suggested_code=suggested_code,
            explanation=explanation,
            confidence=confidence,
            estimated_effort=effort,
            priority=priority,
            safety_score=confidence,
            auto_applicable=auto_applicable
        )
    
    def _generate_improved_code(self, original_code: str, suggestion_type: str, description: str) -> str:
        """Generate improved code using LLM"""
        try:
            prompt = f"""
            Refactoring task: {suggestion_type}
            Description: {description}
            
            Original code:
            ```
            {original_code}
            ```
            
            Please provide the improved version of this code following the refactoring suggestion.
            Return only the improved code without explanations.
            """
            
            response = self.llm_service.generate_response(prompt)
            
            # Extract code from response (simple heuristic)
            if '```' in response:
                code_blocks = response.split('```')
                for i, block in enumerate(code_blocks):
                    if i % 2 == 1:  # Odd indices are code blocks
                        # Remove language identifier if present
                        lines = block.strip().split('\n')
                        if lines and lines[0].strip() in ['python', 'javascript', 'java', 'typescript']:
                            return '\n'.join(lines[1:])
                        return block.strip()
            
            return response.strip()
            
        except Exception as e:
            logger.warning(f"Failed to generate improved code: {e}")
            return f"# Improved version of:\n{original_code}"
    
    def _generate_explanation(self, suggestion_type: str, description: str) -> str:
        """Generate explanation for the refactoring suggestion"""
        explanations = {
            'extract_method': 'Extracting methods improves code readability and reusability by breaking down complex functions into smaller, focused units.',
            'simplify_function': 'Simplifying complex functions reduces cognitive load and makes the code easier to test and maintain.',
            'split_class': 'Splitting large classes follows the Single Responsibility Principle, making each class more focused and maintainable.'
        }
        
        return explanations.get(suggestion_type, description)
    
    def _calculate_file_metrics(self, file_path: Path) -> Dict[str, Any]:
        """Calculate metrics for the file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            lines = content.split('\n')
            non_empty_lines = [line for line in lines if line.strip()]
            
            return {
                'total_lines': len(lines),
                'code_lines': len(non_empty_lines),
                'file_size_bytes': len(content.encode('utf-8')),
                'complexity_score': min(10.0, len(non_empty_lines) / 10),  # Simple heuristic
                'maintainability_index': max(0.0, 10.0 - (len(non_empty_lines) / 50))  # Simple heuristic
            }
        except Exception as e:
            logger.error(f"Error calculating file metrics: {e}")
            return {
                'total_lines': 0,
                'code_lines': 0,
                'file_size_bytes': 0,
                'complexity_score': 0.0,
                'maintainability_index': 0.0
            }
