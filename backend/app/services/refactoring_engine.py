"""
Refactoring Engine for the Intelligent Refactoring Assistant
Handles code refactoring operations and suggestions
"""

import os
import asyncio
import uuid
from typing import List, Dict, Any, Optional
import logging
from pathlib import Path
import git
from datetime import datetime

from ..models.schemas import (
    RefactoringRequest, RefactoringResponse, RefactoringSuggestion,
    ApplyRefactoringResponse, Priority, RefactoringType
)
from .llm_service import LLMService

logger = logging.getLogger(__name__)


class RefactoringEngine:
    """Main refactoring engine that coordinates refactoring operations"""
    
    def __init__(self):
        self.active_refactorings = {}  # Store pending refactorings
    
    async def generate_suggestions(
        self,
        code_content: str,
        file_path: str,
        context: Optional[Dict[str, Any]] = None,
        llm_service: Optional[LLMService] = None
    ) -> RefactoringResponse:
        """Generate refactoring suggestions for given code"""
        logger.info(f"Generating refactoring suggestions for: {file_path}")
        
        if not llm_service:
            llm_service = LLMService()
        
        try:
            # Get AI-powered suggestions
            ai_suggestions = await llm_service.analyze_code_for_refactoring(
                code_content, file_path, context
            )
            
            # Add rule-based suggestions
            rule_based_suggestions = self._generate_rule_based_suggestions(
                code_content, file_path
            )
            
            # Combine and prioritize suggestions
            all_suggestions = ai_suggestions + rule_based_suggestions
            prioritized_suggestions = self._prioritize_suggestions(all_suggestions)
            
            # Calculate effort estimates
            total_effort = self._calculate_total_effort(prioritized_suggestions)
            priority_breakdown = self._calculate_priority_breakdown(prioritized_suggestions)
            
            # Generate summary
            summary = self._generate_suggestions_summary(prioritized_suggestions)
            
            return RefactoringResponse(
                suggestions=prioritized_suggestions,
                total_suggestions=len(prioritized_suggestions),
                estimated_total_effort=total_effort,
                priority_breakdown=priority_breakdown,
                summary=summary
            )
        
        except Exception as e:
            logger.error(f"Failed to generate suggestions: {e}")
            raise
    
    def _generate_rule_based_suggestions(self, code_content: str, file_path: str) -> List[RefactoringSuggestion]:
        """Generate refactoring suggestions based on static analysis rules"""
        suggestions = []
        lines = code_content.splitlines()
        
        # Check for long functions (Python-specific)
        if file_path.endswith('.py'):
            suggestions.extend(self._check_python_patterns(code_content, file_path, lines))
        
        # Check for general patterns
        suggestions.extend(self._check_general_patterns(code_content, file_path, lines))
        
        return suggestions
    
    def _check_python_patterns(self, code_content: str, file_path: str, lines: List[str]) -> List[RefactoringSuggestion]:
        """Check Python-specific patterns"""
        suggestions = []
        
        # Look for functions with many lines
        in_function = False
        function_start = 0
        function_name = ""
        indent_level = 0
        
        for i, line in enumerate(lines):
            stripped = line.strip()
            
            # Detect function definition
            if stripped.startswith('def ') and ':' in stripped:
                if in_function and i - function_start > 25:  # Previous function was long
                    suggestions.append(RefactoringSuggestion(
                        id=str(uuid.uuid4()),
                        type=RefactoringType.EXTRACT_METHOD,
                        title=f"Break down long function '{function_name}'",
                        description=f"Function '{function_name}' has {i - function_start} lines, consider extracting methods",
                        file_path=file_path,
                        line_start=function_start + 1,
                        line_end=i,
                        original_code=f"# Long function: {function_name}",
                        suggested_code="# Extract methods to reduce function size",
                        explanation="Long functions are harder to understand, test, and maintain",
                        confidence=0.8,
                        estimated_impact="Medium - Improves readability and testability",
                        estimated_effort="2-3 hours",
                        priority=Priority.MEDIUM
                    ))
                
                in_function = True
                function_start = i
                function_name = stripped.split('(')[0].replace('def ', '').strip()
                indent_level = len(line) - len(line.lstrip())
            
            # Check if we're still in the function
            elif in_function and line.strip() and not line.startswith(' ' * (indent_level + 1)) and not line.startswith('\t'):
                if i - function_start > 25:  # Function was long
                    suggestions.append(RefactoringSuggestion(
                        id=str(uuid.uuid4()),
                        type=RefactoringType.EXTRACT_METHOD,
                        title=f"Break down long function '{function_name}'",
                        description=f"Function '{function_name}' has {i - function_start} lines",
                        file_path=file_path,
                        line_start=function_start + 1,
                        line_end=i,
                        original_code=f"# Long function: {function_name}",
                        suggested_code="# Extract methods to reduce function size",
                        explanation="Long functions are harder to understand, test, and maintain",
                        confidence=0.8,
                        estimated_impact="Medium - Improves readability and testability",
                        estimated_effort="2-3 hours",
                        priority=Priority.MEDIUM
                    ))
                in_function = False
        
        # Check for duplicate code patterns
        suggestions.extend(self._detect_code_duplication(code_content, file_path, lines))
        
        return suggestions
    
    def _check_general_patterns(self, code_content: str, file_path: str, lines: List[str]) -> List[RefactoringSuggestion]:
        """Check general code patterns across languages"""
        suggestions = []
        
        # Check for TODO/FIXME comments
        for i, line in enumerate(lines):
            if 'TODO' in line.upper() or 'FIXME' in line.upper():
                suggestions.append(RefactoringSuggestion(
                    id=str(uuid.uuid4()),
                    type=RefactoringType.EXTRACT_METHOD,  # Generic type
                    title="Address TODO/FIXME comment",
                    description="Found unresolved TODO or FIXME comment",
                    file_path=file_path,
                    line_start=i + 1,
                    line_end=i + 1,
                    original_code=line.strip(),
                    suggested_code="# Implement the required functionality",
                    explanation="TODO and FIXME comments indicate incomplete or problematic code",
                    confidence=0.6,
                    estimated_impact="Variable - Depends on the specific issue",
                    estimated_effort="1-4 hours",
                    priority=Priority.MEDIUM
                ))
        
        # Check for very long lines
        for i, line in enumerate(lines):
            if len(line) > 120:
                suggestions.append(RefactoringSuggestion(
                    id=str(uuid.uuid4()),
                    type=RefactoringType.EXTRACT_METHOD,
                    title="Break long line for readability",
                    description=f"Line {i+1} is {len(line)} characters long",
                    file_path=file_path,
                    line_start=i + 1,
                    line_end=i + 1,
                    original_code=line[:50] + "..." if len(line) > 50 else line,
                    suggested_code="# Break into multiple lines",
                    explanation="Long lines reduce code readability",
                    confidence=0.9,
                    estimated_impact="Low - Improves readability",
                    estimated_effort="5 minutes",
                    priority=Priority.LOW
                ))
        
        return suggestions
    
    def _detect_code_duplication(self, code_content: str, file_path: str, lines: List[str]) -> List[RefactoringSuggestion]:
        """Detect potential code duplication"""
        suggestions = []
        
        # Simple duplication detection - look for similar line sequences
        min_duplicate_lines = 3
        
        for i in range(len(lines) - min_duplicate_lines):
            sequence = lines[i:i + min_duplicate_lines]
            
            # Skip empty or comment-only sequences
            if not any(line.strip() and not line.strip().startswith('#') for line in sequence):
                continue
            
            # Look for this sequence elsewhere in the file
            for j in range(i + min_duplicate_lines, len(lines) - min_duplicate_lines):
                if lines[j:j + min_duplicate_lines] == sequence:
                    suggestions.append(RefactoringSuggestion(
                        id=str(uuid.uuid4()),
                        type=RefactoringType.REMOVE_DUPLICATION,
                        title="Remove code duplication",
                        description=f"Duplicate code found at lines {i+1}-{i+min_duplicate_lines} and {j+1}-{j+min_duplicate_lines}",
                        file_path=file_path,
                        line_start=i + 1,
                        line_end=i + min_duplicate_lines,
                        original_code='\n'.join(sequence),
                        suggested_code="# Extract to a common function or method",
                        explanation="Code duplication increases maintenance burden and bug risk",
                        confidence=0.7,
                        estimated_impact="Medium - Reduces maintenance overhead",
                        estimated_effort="1-2 hours",
                        priority=Priority.MEDIUM
                    ))
                    break  # Only report first duplicate
        
        return suggestions
    
    def _prioritize_suggestions(self, suggestions: List[RefactoringSuggestion]) -> List[RefactoringSuggestion]:
        """Prioritize refactoring suggestions"""
        # Sort by priority and confidence
        priority_order = {Priority.CRITICAL: 4, Priority.HIGH: 3, Priority.MEDIUM: 2, Priority.LOW: 1}
        
        return sorted(
            suggestions,
            key=lambda s: (priority_order.get(s.priority, 0), s.confidence),
            reverse=True
        )
    
    def _calculate_total_effort(self, suggestions: List[RefactoringSuggestion]) -> str:
        """Calculate total estimated effort"""
        total_minutes = 0
        
        for suggestion in suggestions:
            effort_str = suggestion.estimated_effort.lower()
            
            if 'minute' in effort_str:
                minutes = int(''.join(filter(str.isdigit, effort_str.split('minute')[0])))
                total_minutes += minutes
            elif 'hour' in effort_str:
                hours = float(''.join(filter(lambda x: x.isdigit() or x == '.', effort_str.split('hour')[0])))
                total_minutes += hours * 60
            elif 'day' in effort_str:
                days = float(''.join(filter(lambda x: x.isdigit() or x == '.', effort_str.split('day')[0])))
                total_minutes += days * 8 * 60  # 8 hours per day
        
        if total_minutes < 60:
            return f"{total_minutes} minutes"
        elif total_minutes < 480:  # Less than 8 hours
            return f"{total_minutes / 60:.1f} hours"
        else:
            return f"{total_minutes / 480:.1f} days"
    
    def _calculate_priority_breakdown(self, suggestions: List[RefactoringSuggestion]) -> Dict[Priority, int]:
        """Calculate breakdown of suggestions by priority"""
        breakdown = {priority: 0 for priority in Priority}
        
        for suggestion in suggestions:
            breakdown[suggestion.priority] += 1
        
        return breakdown
    
    def _generate_suggestions_summary(self, suggestions: List[RefactoringSuggestion]) -> str:
        """Generate summary of refactoring suggestions"""
        if not suggestions:
            return "No refactoring suggestions found. Code appears to be in good condition."
        
        priority_counts = self._calculate_priority_breakdown(suggestions)
        
        summary_parts = []
        
        if priority_counts[Priority.CRITICAL] > 0:
            summary_parts.append(f"{priority_counts[Priority.CRITICAL]} critical issues requiring immediate attention")
        
        if priority_counts[Priority.HIGH] > 0:
            summary_parts.append(f"{priority_counts[Priority.HIGH]} high-priority improvements")
        
        if priority_counts[Priority.MEDIUM] > 0:
            summary_parts.append(f"{priority_counts[Priority.MEDIUM]} medium-priority enhancements")
        
        if priority_counts[Priority.LOW] > 0:
            summary_parts.append(f"{priority_counts[Priority.LOW]} low-priority optimizations")
        
        summary = f"Found {len(suggestions)} refactoring opportunities: " + ", ".join(summary_parts)
        
        # Add recommendation
        if priority_counts[Priority.CRITICAL] > 0:
            summary += ". Recommend addressing critical issues immediately."
        elif priority_counts[Priority.HIGH] > 3:
            summary += ". Consider dedicating a sprint to address high-priority items."
        else:
            summary += ". Gradually address improvements during regular development."
        
        return summary
    
    async def apply_refactoring(
        self,
        file_path: str,
        refactoring_id: str,
        auto_commit: bool = False
    ) -> ApplyRefactoringResponse:
        """Apply a specific refactoring suggestion"""
        logger.info(f"Applying refactoring {refactoring_id} to {file_path}")
        
        try:
            # Get the refactoring details
            if refactoring_id not in self.active_refactorings:
                raise ValueError(f"Refactoring {refactoring_id} not found")
            
            refactoring = self.active_refactorings[refactoring_id]
            
            # Read the current file
            with open(file_path, 'r', encoding='utf-8') as f:
                current_content = f.read()
            
            # Apply the refactoring (simplified implementation)
            modified_content = self._apply_refactoring_changes(
                current_content, refactoring
            )
            
            # Write the modified content back
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(modified_content)
            
            changes_description = f"Applied {refactoring['type']} refactoring"
            
            # Commit if requested
            commit_hash = None
            if auto_commit:
                commit_hash = await self._commit_changes(file_path, refactoring)
            
            # Remove from active refactorings
            del self.active_refactorings[refactoring_id]
            
            return ApplyRefactoringResponse(
                success=True,
                refactoring_id=refactoring_id,
                file_path=file_path,
                changes_applied=changes_description,
                commit_hash=commit_hash,
                message="Refactoring applied successfully"
            )
        
        except Exception as e:
            logger.error(f"Failed to apply refactoring: {e}")
            return ApplyRefactoringResponse(
                success=False,
                refactoring_id=refactoring_id,
                file_path=file_path,
                changes_applied="",
                message=f"Failed to apply refactoring: {str(e)}"
            )
    
    def _apply_refactoring_changes(self, content: str, refactoring: Dict[str, Any]) -> str:
        """Apply refactoring changes to content"""
        # This is a simplified implementation
        # In a real system, this would use AST manipulation or more sophisticated techniques
        
        lines = content.splitlines()
        
        # For demonstration, just add a comment indicating the refactoring was applied
        refactoring_comment = f"# Refactoring applied: {refactoring.get('type', 'unknown')}"
        
        if refactoring.get('line_start', 1) <= len(lines):
            line_index = refactoring.get('line_start', 1) - 1
            lines.insert(line_index, refactoring_comment)
        
        return '\n'.join(lines)
    
    async def _commit_changes(self, file_path: str, refactoring: Dict[str, Any]) -> Optional[str]:
        """Commit refactoring changes to git"""
        try:
            # Get repository root
            repo_path = self._find_git_repo(file_path)
            if not repo_path:
                logger.warning("No git repository found")
                return None
            
            repo = git.Repo(repo_path)
            
            # Add the file
            repo.index.add([file_path])
            
            # Generate commit message using LLM
            llm_service = LLMService()
            commit_message = await llm_service.generate_commit_message(
                f"Applied {refactoring.get('type', 'refactoring')} to {file_path}",
                refactoring.get('type', 'refactoring')
            )
            
            # Commit
            commit = repo.index.commit(commit_message)
            
            logger.info(f"Committed changes: {commit.hexsha}")
            return commit.hexsha
        
        except Exception as e:
            logger.error(f"Failed to commit changes: {e}")
            return None
    
    def _find_git_repo(self, file_path: str) -> Optional[str]:
        """Find the git repository root for a file"""
        current_path = Path(file_path).parent
        
        while current_path != current_path.parent:
            if (current_path / '.git').exists():
                return str(current_path)
            current_path = current_path.parent
        
        return None
    
    def store_refactoring(self, suggestion: RefactoringSuggestion) -> str:
        """Store a refactoring suggestion for later application"""
        refactoring_data = {
            'type': suggestion.type,
            'file_path': suggestion.file_path,
            'line_start': suggestion.line_start,
            'line_end': suggestion.line_end,
            'original_code': suggestion.original_code,
            'suggested_code': suggestion.suggested_code,
            'timestamp': datetime.now().isoformat()
        }
        
        self.active_refactorings[suggestion.id] = refactoring_data
        return suggestion.id
