"""
Contextual Refactoring Engine
Advanced refactoring engine that considers project-wide context and dependencies
"""

import ast
import os
from typing import Dict, List, Optional, Any, Tuple
from pathlib import Path
import logging
from dataclasses import dataclass, asdict

from .dependency_analyzer import DependencyAnalyzer
from .impact_analyzer import ImpactAnalyzer, RefactoringType, RefactoringImpact, ImpactLevel
from .llm_service import LLMService

logger = logging.getLogger(__name__)

@dataclass
class ContextualRefactoringSuggestion:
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
    estimated_impact: str
    estimated_effort: str
    priority: str
    
    # New contextual fields
    impact_analysis: RefactoringImpact
    affected_files: List[str]
    dependencies: List[str]
    safety_score: float
    auto_applicable: bool
    requires_review: bool
    project_context: Dict[str, Any]

@dataclass
class ProjectRefactoringPlan:
    project_path: str
    total_suggestions: int
    safe_suggestions: int
    risky_suggestions: int
    estimated_total_effort: float
    suggestions_by_priority: Dict[str, List[ContextualRefactoringSuggestion]]
    dependency_graph: Dict[str, Any]
    project_metrics: Dict[str, Any]

class ContextualRefactoringEngine:
    """Advanced refactoring engine with project-wide context awareness"""
    
    def __init__(self, llm_service: LLMService):
        self.llm_service = llm_service
        self.dependency_analyzer = DependencyAnalyzer()
        self.impact_analyzer = ImpactAnalyzer(self.dependency_analyzer)
        self.project_context = {}
        
    def analyze_project_for_refactoring(self, project_path: str) -> ProjectRefactoringPlan:
        """Analyze entire project and generate contextual refactoring suggestions"""
        logger.info(f"Starting contextual refactoring analysis for project: {project_path}")

        # Step 1: Analyze project dependencies and structure
        dependency_analysis = self.dependency_analyzer.analyze_project(project_path)
        self.project_context = dependency_analysis

        # Step 2: Find refactoring opportunities in each file
        all_suggestions = []
        source_files = self._get_source_files(project_path)

        for file_path in source_files:
            try:
                file_suggestions = self._analyze_file_for_refactoring(file_path)
                all_suggestions.extend(file_suggestions)
            except Exception as e:
                logger.warning(f"Failed to analyze file {file_path}: {e}")

        # Step 3: Prioritize suggestions based on project context
        prioritized_suggestions = self._prioritize_suggestions(all_suggestions)

        # Step 4: Group suggestions and create plan
        plan = self._create_refactoring_plan(project_path, prioritized_suggestions, dependency_analysis)

        logger.info(f"Generated {len(all_suggestions)} contextual refactoring suggestions")
        return plan
    
    def _get_source_files(self, project_path: str) -> List[Path]:
        """Get all source files in the project"""
        project_path = Path(project_path)
        source_files = []

        exclude_dirs = {
            'node_modules', '.git', '__pycache__', '.pytest_cache',
            'venv', 'env', '.env', 'dist', 'build', 'target',
            '.vscode', '.idea', 'coverage', '.coverage'
        }

        supported_extensions = {'.py', '.js', '.ts', '.jsx', '.tsx', '.java', '.cpp', '.c', '.cs'}

        for root, dirs, files in os.walk(project_path):
            dirs[:] = [d for d in dirs if d not in exclude_dirs]

            for file in files:
                file_path = Path(root) / file
                if file_path.suffix in supported_extensions:
                    source_files.append(file_path)

        return source_files

    def _analyze_file_for_refactoring(self, file_path: Path) -> List[ContextualRefactoringSuggestion]:
        """Analyze a single file for refactoring opportunities with context"""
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
            return []
        
        return suggestions
    
    def _analyze_javascript_file(self, file_path: Path, content: str) -> List[ContextualRefactoringSuggestion]:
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
                
                if func_lines > 25:
                    suggestion = self._create_contextual_suggestion(
                        RefactoringType.EXTRACT_METHOD,
                        f"extract_method_line_{line_num}",
                        str(file_path),
                        line_num,
                        line_num + func_lines,
                        f"Extract method from long function",
                        "Long functions are harder to understand and maintain. Consider extracting logical blocks into separate methods.",
                        {"function_name": "unknown", "complexity": 0}
                    )
                    if suggestion:
                        suggestions.append(suggestion)
        
        return suggestions
    
    def _analyze_python_file(self, file_path: Path, content: str) -> List[ContextualRefactoringSuggestion]:
        """Analyze Python file for contextual refactoring opportunities"""
        suggestions = []
        
        try:
            tree = ast.parse(content)
        except SyntaxError as e:
            logger.warning(f"Syntax error in {file_path}: {e}")
            return suggestions
        
        class RefactoringVisitor(ast.NodeVisitor):
            def __init__(self, engine):
                self.engine = engine
                self.suggestions = []
                self.current_class = None
                self.current_function = None
            
            def visit_FunctionDef(self, node):
                old_function = self.current_function
                self.current_function = node.name
                
                logger.info(f"Analyzing function '{node.name}' with {len(node.body)} statements")
                
                # Check for long functions
                if self._is_long_function(node):
                    logger.info(f"Function '{node.name}' is long, creating suggestion")
                    suggestion = self._create_extract_method_suggestion(node, file_path)
                    if suggestion:
                        self.suggestions.append(suggestion)
                        logger.info(f"Added extract method suggestion for '{node.name}'")
                
                # Check for complex functions
                if self._is_complex_function(node):
                    suggestion = self._create_simplify_function_suggestion(node, file_path)
                    if suggestion:
                        self.suggestions.append(suggestion)
                
                # Check for duplicate code patterns
                if self._has_duplicate_patterns(node):
                    suggestion = self._create_extract_common_code_suggestion(node, file_path)
                    if suggestion:
                        self.suggestions.append(suggestion)
                
                self.generic_visit(node)
                self.current_function = old_function
            
            def visit_ClassDef(self, node):
                old_class = self.current_class
                self.current_class = node.name
                
                # Check for large classes
                if self._is_large_class(node):
                    suggestion = self._create_extract_class_suggestion(node, file_path)
                    if suggestion:
                        self.suggestions.append(suggestion)
                
                # Check for god classes (too many responsibilities)
                if self._is_god_class(node):
                    suggestion = self._create_split_class_suggestion(node, file_path)
                    if suggestion:
                        self.suggestions.append(suggestion)
                
                self.generic_visit(node)
                self.current_class = old_class
            
            def _is_long_function(self, node):
                return len(node.body) > 5  # Reduced threshold for better detection
            
            def _is_complex_function(self, node):
                complexity = self._calculate_cyclomatic_complexity(node)
                return complexity > 3  # Reduced threshold for better detection
            
            def _is_large_class(self, node):
                method_count = sum(1 for n in node.body if isinstance(n, ast.FunctionDef))
                return method_count > 3  # Reduced threshold for better detection
            
            def _is_god_class(self, node):
                # Simple heuristic: too many different types of operations
                method_names = [n.name for n in node.body if isinstance(n, ast.FunctionDef)]
                return len(method_names) > 20
            
            def _has_duplicate_patterns(self, node):
                # This would need more sophisticated analysis
                return False
            
            def _calculate_cyclomatic_complexity(self, node):
                complexity = 1  # Base complexity
                
                class ComplexityVisitor(ast.NodeVisitor):
                    def __init__(self):
                        self.complexity = 0
                    
                    def visit_If(self, node):
                        self.complexity += 1
                        self.generic_visit(node)
                    
                    def visit_For(self, node):
                        self.complexity += 1
                        self.generic_visit(node)
                    
                    def visit_While(self, node):
                        self.complexity += 1
                        self.generic_visit(node)
                    
                    def visit_ExceptHandler(self, node):
                        self.complexity += 1
                        self.generic_visit(node)
                
                visitor = ComplexityVisitor()
                visitor.visit(node)
                return complexity + visitor.complexity
            
            def _create_extract_method_suggestion(self, node, file_path):
                import asyncio
                return asyncio.run(self.engine._create_contextual_suggestion(
                    RefactoringType.EXTRACT_METHOD,
                    f"extract_method_{node.name}",
                    str(file_path),
                    node.lineno,
                    node.lineno + len(node.body),
                    f"Extract method from long function '{node.name}'",
                    "Long functions are harder to understand and maintain. Consider extracting logical blocks into separate methods.",
                    {"function_name": node.name, "complexity": self._calculate_cyclomatic_complexity(node)}
                ))
            
            def _create_simplify_function_suggestion(self, node, file_path):
                import asyncio
                return asyncio.run(self.engine._create_contextual_suggestion(
                    RefactoringType.RENAME_FUNCTION,  # Placeholder, would be SIMPLIFY_FUNCTION
                    f"simplify_{node.name}",
                    str(file_path),
                    node.lineno,
                    node.lineno + len(node.body),
                    f"Simplify complex function '{node.name}'",
                    "Complex functions with high cyclomatic complexity are prone to bugs and hard to test.",
                    {"function_name": node.name, "complexity": self._calculate_cyclomatic_complexity(node)}
                ))
            
            def _create_extract_common_code_suggestion(self, node, file_path):
                return None  # Placeholder for duplicate code detection
            
            def _create_extract_class_suggestion(self, node, file_path):
                import asyncio
                return asyncio.run(self.engine._create_contextual_suggestion(
                    RefactoringType.EXTRACT_CLASS,
                    f"extract_class_{node.name}",
                    str(file_path),
                    node.lineno,
                    node.lineno + len(node.body),
                    f"Extract functionality from large class '{node.name}'",
                    "Large classes violate the Single Responsibility Principle. Consider extracting related functionality into separate classes.",
                    {"class_name": node.name, "method_count": len([n for n in node.body if isinstance(n, ast.FunctionDef)])}
                ))
            
            def _create_split_class_suggestion(self, node, file_path):
                import asyncio
                return asyncio.run(self.engine._create_contextual_suggestion(
                    RefactoringType.EXTRACT_CLASS,
                    f"split_class_{node.name}",
                    str(file_path),
                    node.lineno,
                    node.lineno + len(node.body),
                    f"Split god class '{node.name}' into focused classes",
                    "Classes with too many responsibilities are hard to maintain. Consider splitting into multiple focused classes.",
                    {"class_name": node.name, "responsibility_count": "multiple"}
                ))
        
        visitor = RefactoringVisitor(self)
        visitor.visit(tree)
        suggestions.extend(visitor.suggestions)
        
        return suggestions
    
    def _analyze_javascript_file(self, file_path: Path, content: str) -> List[ContextualRefactoringSuggestion]:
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
                
                if func_lines > 25:
                    suggestion = asyncio.run(self._create_contextual_suggestion(
                        RefactoringType.EXTRACT_METHOD,
                        f"extract_method_line_{line_num}",
                        str(file_path),
                        line_num,
                        line_num + func_lines,
                        "Extract method from long function",
                        "Long functions are harder to understand and maintain.",
                        {"estimated_lines": func_lines}
                    ))
                    if suggestion:
                        suggestions.append(suggestion)
        
        return suggestions
    
    def _analyze_java_file(self, file_path: Path, content: str) -> List[ContextualRefactoringSuggestion]:
        """Analyze Java file for refactoring opportunities"""
        suggestions = []
        lines = content.split('\n')
        
        # Simple pattern-based analysis for Java
        class_line_count = 0
        in_class = False
        
        for line_num, line in enumerate(lines, 1):
            line = line.strip()
            
            if 'class ' in line and '{' in line:
                in_class = True
                class_start = line_num
                class_line_count = 0
            elif in_class:
                class_line_count += 1
                if class_line_count > 100:
                    suggestion = asyncio.run(self._create_contextual_suggestion(
                        RefactoringType.EXTRACT_CLASS,
                        f"extract_class_line_{class_start}",
                        str(file_path),
                        class_start,
                        line_num,
                        "Extract functionality from large class",
                        "Large classes violate the Single Responsibility Principle.",
                        {"estimated_lines": class_line_count}
                    ))
                    if suggestion:
                        suggestions.append(suggestion)
                    in_class = False
        
        return suggestions
    
    async def _create_contextual_suggestion(
        self,
        refactoring_type: RefactoringType,
        suggestion_id: str,
        file_path: str,
        line_start: int,
        line_end: int,
        title: str,
        description: str,
        additional_params: Dict[str, Any]
    ) -> Optional[ContextualRefactoringSuggestion]:
        """Create a contextual refactoring suggestion with impact analysis"""
        
        try:
            # Get the original code
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                original_code = ''.join(lines[line_start-1:line_end])
        except Exception as e:
            logger.warning(f"Could not read code from {file_path}: {e}")
            return None
        
        # Analyze impact
        symbol_name = additional_params.get('function_name') or additional_params.get('class_name', 'unknown')
        
        try:
            impact_analysis = self.impact_analyzer.analyze_refactoring_impact(
                refactoring_type, file_path, symbol_name, None, additional_params
            )
        except Exception as e:
            logger.warning(f"Could not analyze impact for {symbol_name}: {e}")
            # Create a default impact analysis
            impact_analysis = RefactoringImpact(
                refactoring_type=refactoring_type,
                target_symbol=symbol_name,
                target_file=file_path,
                impact_level=ImpactLevel.MEDIUM,
                affected_files=[file_path],
                affected_symbols=[symbol_name],
                risk_factors=[],
                required_changes=[],
                estimated_effort_hours=2.0,
                confidence_score=0.7,
                warnings=[],
                recommendations=[]
            )
        
        # Validate safety
        safety_validation = self.impact_analyzer.validate_refactoring_safety(impact_analysis)
        
        # Generate improved code using LLM
        suggested_code = await self._generate_improved_code(
            original_code, refactoring_type, description, additional_params
        )
        
        # Calculate priority
        priority = self._calculate_priority(impact_analysis, additional_params)
        
        return ContextualRefactoringSuggestion(
            id=suggestion_id,
            type=refactoring_type.value,
            title=title,
            description=description,
            file_path=file_path,
            line_start=line_start,
            line_end=line_end,
            original_code=original_code.strip(),
            suggested_code=suggested_code,
            explanation=self._generate_explanation(refactoring_type, impact_analysis),
            confidence=impact_analysis.confidence_score,
            estimated_impact=impact_analysis.impact_level.value,
            estimated_effort=f"{impact_analysis.estimated_effort_hours} hours",
            priority=priority,
            impact_analysis=impact_analysis,
            affected_files=impact_analysis.affected_files,
            dependencies=self.dependency_analyzer.get_file_dependencies(file_path),
            safety_score=impact_analysis.confidence_score,
            auto_applicable=safety_validation['can_auto_apply'],
            requires_review=safety_validation['requires_review'],
            project_context={
                'total_files': self.project_context.get('total_files', 0),
                'total_symbols': self.project_context.get('total_symbols', 0),
                'dependency_depth': len(impact_analysis.affected_files)
            }
        )
    
    async def _generate_improved_code(
        self,
        original_code: str,
        refactoring_type: RefactoringType,
        description: str,
        additional_params: Dict[str, Any]
    ) -> str:
        """Generate improved code using OpenAI LLM"""
        try:
            prompt = f"""
            Refactoring task: {refactoring_type.value}
            Description: {description}
            
            Original code:
            ```
            {original_code}
            ```
            
            Please provide the improved version of this code following the refactoring suggestion.
            Return only the improved code without explanations.
            """
            
            response = await self.llm_service.generate_response(prompt)
            
            # Extract code from response
            if '```' in response.content:
                code_blocks = response.content.split('```')
                for i, block in enumerate(code_blocks):
                    if i % 2 == 1:  # Odd indices are code blocks
                        lines = block.strip().split('\n')
                        if lines and lines[0].strip() in ['python', 'javascript', 'java', 'typescript']:
                            return '\n'.join(lines[1:])
                        return block.strip()
            
            return response.content.strip()
            
        except Exception as e:
            logger.warning(f"OpenAI code generation failed: {e}")
            return original_code
    
    def _generate_explanation(self, refactoring_type: RefactoringType, impact_analysis: RefactoringImpact) -> str:
        """Generate explanation for the refactoring suggestion"""
        
        base_explanations = {
            RefactoringType.EXTRACT_METHOD: "Extracting methods improves code readability and reusability by breaking down complex functions into smaller, focused units.",
            RefactoringType.EXTRACT_CLASS: "Extracting classes helps follow the Single Responsibility Principle and makes the codebase more modular.",
            RefactoringType.RENAME_FUNCTION: "Renaming functions with descriptive names improves code self-documentation and maintainability.",
            RefactoringType.RENAME_CLASS: "Renaming classes to better reflect their purpose makes the code more understandable.",
        }
        
        explanation = base_explanations.get(refactoring_type, "This refactoring will improve code quality and maintainability.")
        
        if impact_analysis.affected_files:
            explanation += f" This change will affect {len(impact_analysis.affected_files)} files in your project."
        
        if impact_analysis.warnings:
            explanation += f" Please note: {'; '.join(impact_analysis.warnings[:2])}"
        
        return explanation
    
    def _calculate_priority(self, impact_analysis: RefactoringImpact, additional_params: Dict[str, Any]) -> str:
        """Calculate priority based on impact analysis and code metrics"""
        
        # Base priority on impact level and confidence
        if impact_analysis.impact_level == ImpactLevel.CRITICAL:
            return "critical"
        elif impact_analysis.impact_level == ImpactLevel.HIGH:
            return "high"
        elif impact_analysis.confidence_score > 0.8:
            return "medium"
        else:
            return "low"
    
    def _prioritize_suggestions(self, suggestions: List[ContextualRefactoringSuggestion]) -> List[ContextualRefactoringSuggestion]:
        """Prioritize suggestions based on project context and impact"""
        
        def priority_score(suggestion):
            score = 0
            
            # Higher score for higher confidence
            score += suggestion.confidence * 10
            
            # Higher score for safer refactoring
            score += suggestion.safety_score * 5
            
            # Lower score for higher impact (more risky)
            impact_penalty = {
                "safe": 0, "low": 1, "medium": 3, "high": 5, "critical": 10
            }.get(suggestion.estimated_impact, 3)
            score -= impact_penalty
            
            # Higher score for auto-applicable suggestions
            if suggestion.auto_applicable:
                score += 3
            
            return score
        
        return sorted(suggestions, key=priority_score, reverse=True)
    
    def _create_refactoring_plan(
        self,
        project_path: str,
        suggestions: List[ContextualRefactoringSuggestion],
        dependency_analysis: Dict[str, Any]
    ) -> ProjectRefactoringPlan:
        """Create a comprehensive refactoring plan"""
        
        # Group suggestions by priority
        suggestions_by_priority = {
            "critical": [],
            "high": [],
            "medium": [],
            "low": []
        }
        
        safe_count = 0
        risky_count = 0
        total_effort = 0.0
        
        for suggestion in suggestions:
            suggestions_by_priority[suggestion.priority].append(suggestion)
            
            if suggestion.auto_applicable:
                safe_count += 1
            else:
                risky_count += 1
            
            # Parse effort hours
            try:
                effort_str = suggestion.estimated_effort.replace(' hours', '')
                total_effort += float(effort_str)
            except:
                total_effort += 2.0  # Default effort
        
        # Calculate project metrics
        project_metrics = {
            'code_quality_score': self._calculate_code_quality_score(suggestions),
            'technical_debt_hours': total_effort,
            'refactoring_coverage': len(suggestions) / max(dependency_analysis.get('total_files', 1), 1),
            'safety_ratio': safe_count / max(len(suggestions), 1)
        }
        
        return ProjectRefactoringPlan(
            project_path=project_path,
            total_suggestions=len(suggestions),
            safe_suggestions=safe_count,
            risky_suggestions=risky_count,
            estimated_total_effort=total_effort,
            suggestions_by_priority=suggestions_by_priority,
            dependency_graph=dependency_analysis.get('dependency_graph', {}),
            project_metrics=project_metrics
        )
    
    def _calculate_code_quality_score(self, suggestions: List[ContextualRefactoringSuggestion]) -> float:
        """Calculate overall code quality score based on suggestions"""
        if not suggestions:
            return 8.5  # Default good score
        
        # Lower score means more issues found
        base_score = 10.0
        penalty_per_suggestion = 0.1
        
        score = base_score - (len(suggestions) * penalty_per_suggestion)
        return max(1.0, min(10.0, score))
    
    def apply_contextual_refactoring(
        self,
        suggestion: ContextualRefactoringSuggestion,
        auto_commit: bool = False
    ) -> Dict[str, Any]:
        """Apply a contextual refactoring with safety checks"""
        
        if not suggestion.auto_applicable and not suggestion.requires_review:
            return {
                'success': False,
                'message': 'This refactoring requires manual review before application',
                'suggestion_id': suggestion.id
            }
        
        try:
            # Apply the changes
            with open(suggestion.file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            # Replace the code
            new_lines = lines.copy()
            new_lines[suggestion.line_start-1:suggestion.line_end] = [suggestion.suggested_code + '\n']
            
            # Write back to file
            with open(suggestion.file_path, 'w', encoding='utf-8') as f:
                f.writelines(new_lines)
            
            return {
                'success': True,
                'message': 'Refactoring applied successfully',
                'suggestion_id': suggestion.id,
                'affected_files': [suggestion.file_path],
                'changes_made': [
                    f"Applied {suggestion.type} refactoring to {suggestion.file_path}"
                ]
            }
            
        except Exception as e:
            logger.error(f"Failed to apply refactoring {suggestion.id}: {e}")
            return {
                'success': False,
                'message': f'Failed to apply refactoring: {str(e)}',
                'suggestion_id': suggestion.id
            }
