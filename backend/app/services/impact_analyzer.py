"""
Impact Analyzer Service
Analyzes the impact of refactoring changes across the entire project
"""

import ast
import re
from typing import Dict, List, Set, Optional, Tuple, Any
from pathlib import Path
import logging
from dataclasses import dataclass
from enum import Enum

from .dependency_analyzer import DependencyAnalyzer, Symbol, Dependency, DependencyType

logger = logging.getLogger(__name__)

class RefactoringType(Enum):
    RENAME_FUNCTION = "rename_function"
    RENAME_CLASS = "rename_class"
    RENAME_VARIABLE = "rename_variable"
    EXTRACT_METHOD = "extract_method"
    EXTRACT_CLASS = "extract_class"
    MOVE_METHOD = "move_method"
    MOVE_CLASS = "move_class"
    CHANGE_SIGNATURE = "change_signature"
    INLINE_METHOD = "inline_method"
    REMOVE_PARAMETER = "remove_parameter"
    ADD_PARAMETER = "add_parameter"

class ImpactLevel(Enum):
    SAFE = "safe"           # No external dependencies affected
    LOW = "low"             # Few files affected, low risk
    MEDIUM = "medium"       # Multiple files affected, medium risk
    HIGH = "high"           # Many files affected, high risk
    CRITICAL = "critical"   # Core functionality affected, very high risk

@dataclass
class RefactoringImpact:
    refactoring_type: RefactoringType
    target_symbol: str
    target_file: str
    impact_level: ImpactLevel
    affected_files: List[str]
    affected_symbols: List[str]
    risk_factors: List[str]
    required_changes: List[Dict[str, Any]]
    estimated_effort_hours: float
    confidence_score: float
    warnings: List[str]
    recommendations: List[str]

@dataclass
class ChangeRequirement:
    file_path: str
    line_number: int
    old_code: str
    new_code: str
    change_type: str
    description: str
    risk_level: str

class ImpactAnalyzer:
    """Analyzes the impact of refactoring changes across the project"""
    
    def __init__(self, dependency_analyzer: DependencyAnalyzer):
        self.dependency_analyzer = dependency_analyzer
        self.project_symbols = {}
        self.symbol_usages = {}
        
    def analyze_refactoring_impact(
        self, 
        refactoring_type: RefactoringType,
        target_file: str,
        target_symbol: str,
        new_name: Optional[str] = None,
        additional_params: Optional[Dict[str, Any]] = None
    ) -> RefactoringImpact:
        """Analyze the impact of a specific refactoring operation"""
        
        logger.info(f"Analyzing impact for {refactoring_type.value} on {target_symbol} in {target_file}")
        
        # Find all usages of the target symbol
        usages = self._find_symbol_usages(target_symbol, target_file)
        
        # Determine affected files
        affected_files = list(set([usage['file'] for usage in usages]))
        
        # Calculate impact level
        impact_level = self._calculate_impact_level(
            refactoring_type, target_symbol, affected_files, usages
        )
        
        # Identify risk factors
        risk_factors = self._identify_risk_factors(
            refactoring_type, target_symbol, target_file, usages
        )
        
        # Generate required changes
        required_changes = self._generate_required_changes(
            refactoring_type, target_symbol, new_name, usages, additional_params
        )
        
        # Estimate effort
        effort_hours = self._estimate_effort(refactoring_type, len(affected_files), len(usages))
        
        # Calculate confidence score
        confidence_score = self._calculate_confidence_score(
            refactoring_type, impact_level, risk_factors
        )
        
        # Generate warnings and recommendations
        warnings = self._generate_warnings(refactoring_type, risk_factors, impact_level)
        recommendations = self._generate_recommendations(
            refactoring_type, impact_level, risk_factors
        )
        
        return RefactoringImpact(
            refactoring_type=refactoring_type,
            target_symbol=target_symbol,
            target_file=target_file,
            impact_level=impact_level,
            affected_files=affected_files,
            affected_symbols=[target_symbol],
            risk_factors=risk_factors,
            required_changes=required_changes,
            estimated_effort_hours=effort_hours,
            confidence_score=confidence_score,
            warnings=warnings,
            recommendations=recommendations
        )
    
    def _find_symbol_usages(self, symbol_name: str, file_path: str) -> List[Dict[str, Any]]:
        """Find all usages of a symbol across the project"""
        usages = []
        
        # Get all files in the project
        for file_symbols in self.dependency_analyzer.symbols.values():
            for symbol in file_symbols:
                if symbol.name == symbol_name and symbol.file_path != file_path:
                    # This is a reference to our target symbol
                    usages.append({
                        'file': symbol.file_path,
                        'line': symbol.line_number,
                        'type': 'definition',
                        'context': f"{symbol.type} {symbol.name}",
                        'scope': symbol.scope
                    })
        
        # Find actual usages in code (this would need more sophisticated analysis)
        usages.extend(self._find_code_references(symbol_name, file_path))
        
        return usages
    
    def _find_code_references(self, symbol_name: str, origin_file: str) -> List[Dict[str, Any]]:
        """Find references to a symbol in code using text analysis"""
        references = []
        
        # Get files that import from the origin file
        dependent_files = self.dependency_analyzer.get_file_dependencies(origin_file)
        
        for file_path in dependent_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    lines = content.split('\n')
                
                for line_num, line in enumerate(lines, 1):
                    # Simple pattern matching for symbol usage
                    if re.search(rf'\b{re.escape(symbol_name)}\b', line):
                        references.append({
                            'file': file_path,
                            'line': line_num,
                            'type': 'usage',
                            'context': line.strip(),
                            'scope': 'unknown'
                        })
            except Exception as e:
                logger.warning(f"Could not analyze file {file_path}: {e}")
        
        return references
    
    def _calculate_impact_level(
        self, 
        refactoring_type: RefactoringType,
        symbol_name: str,
        affected_files: List[str],
        usages: List[Dict[str, Any]]
    ) -> ImpactLevel:
        """Calculate the impact level of the refactoring"""
        
        num_files = len(affected_files)
        num_usages = len(usages)
        
        # Base impact on number of affected files and usages
        if num_files == 0 and num_usages == 0:
            return ImpactLevel.SAFE
        elif num_files <= 2 and num_usages <= 5:
            return ImpactLevel.LOW
        elif num_files <= 5 and num_usages <= 15:
            return ImpactLevel.MEDIUM
        elif num_files <= 10 and num_usages <= 30:
            return ImpactLevel.HIGH
        else:
            return ImpactLevel.CRITICAL
    
    def _identify_risk_factors(
        self,
        refactoring_type: RefactoringType,
        symbol_name: str,
        file_path: str,
        usages: List[Dict[str, Any]]
    ) -> List[str]:
        """Identify potential risk factors for the refactoring"""
        risk_factors = []
        
        # Check for public API usage
        if any('public' in usage.get('scope', '') for usage in usages):
            risk_factors.append("Symbol is part of public API")
        
        # Check for external library usage
        external_files = [u['file'] for u in usages if 'node_modules' in u['file'] or 'site-packages' in u['file']]
        if external_files:
            risk_factors.append("Symbol used by external libraries")
        
        # Check for test files
        test_files = [u['file'] for u in usages if any(test_pattern in u['file'].lower() 
                     for test_pattern in ['test', 'spec', '__test__'])]
        if test_files:
            risk_factors.append(f"Symbol used in {len(test_files)} test files")
        
        # Check for configuration files
        config_files = [u['file'] for u in usages if any(config_pattern in u['file'].lower() 
                       for config_pattern in ['config', 'settings', '.env'])]
        if config_files:
            risk_factors.append("Symbol used in configuration files")
        
        # Check for inheritance or interface implementation
        if refactoring_type in [RefactoringType.RENAME_CLASS, RefactoringType.MOVE_CLASS]:
            # This would need more sophisticated analysis
            risk_factors.append("May affect inheritance hierarchy")
        
        # Check for dynamic usage (eval, getattr, etc.)
        dynamic_usage = any('eval' in usage.get('context', '') or 'getattr' in usage.get('context', '') 
                           for usage in usages)
        if dynamic_usage:
            risk_factors.append("Symbol may be used dynamically")
        
        return risk_factors
    
    def _generate_required_changes(
        self,
        refactoring_type: RefactoringType,
        symbol_name: str,
        new_name: Optional[str],
        usages: List[Dict[str, Any]],
        additional_params: Optional[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Generate the list of required changes for the refactoring"""
        changes = []
        
        if refactoring_type in [RefactoringType.RENAME_FUNCTION, RefactoringType.RENAME_CLASS, RefactoringType.RENAME_VARIABLE]:
            if not new_name:
                return changes
            
            for usage in usages:
                change = {
                    'file_path': usage['file'],
                    'line_number': usage['line'],
                    'change_type': 'rename',
                    'old_code': usage['context'],
                    'new_code': usage['context'].replace(symbol_name, new_name),
                    'description': f"Rename {symbol_name} to {new_name}",
                    'risk_level': 'low',
                    'automatic': True
                }
                changes.append(change)
        
        elif refactoring_type == RefactoringType.EXTRACT_METHOD:
            # For extract method, we need to add the new method and update calls
            changes.append({
                'file_path': additional_params.get('target_file', ''),
                'line_number': additional_params.get('insertion_line', 0),
                'change_type': 'add_method',
                'old_code': '',
                'new_code': additional_params.get('new_method_code', ''),
                'description': f"Add extracted method {additional_params.get('new_method_name', '')}",
                'risk_level': 'medium',
                'automatic': True
            })
        
        elif refactoring_type == RefactoringType.CHANGE_SIGNATURE:
            # Update all function calls with new signature
            for usage in usages:
                if usage['type'] == 'usage':
                    change = {
                        'file_path': usage['file'],
                        'line_number': usage['line'],
                        'change_type': 'update_call',
                        'old_code': usage['context'],
                        'new_code': self._update_function_call(
                            usage['context'], symbol_name, additional_params
                        ),
                        'description': f"Update function call signature for {symbol_name}",
                        'risk_level': 'high',
                        'automatic': False  # Requires manual review
                    }
                    changes.append(change)
        
        return changes
    
    def _update_function_call(self, code_line: str, function_name: str, params: Dict[str, Any]) -> str:
        """Update a function call with new parameters"""
        # This is a simplified implementation
        # In practice, this would need sophisticated AST manipulation
        return code_line  # Placeholder
    
    def _estimate_effort(self, refactoring_type: RefactoringType, num_files: int, num_usages: int) -> float:
        """Estimate the effort required for the refactoring in hours"""
        
        base_effort = {
            RefactoringType.RENAME_FUNCTION: 0.5,
            RefactoringType.RENAME_CLASS: 1.0,
            RefactoringType.RENAME_VARIABLE: 0.25,
            RefactoringType.EXTRACT_METHOD: 2.0,
            RefactoringType.EXTRACT_CLASS: 4.0,
            RefactoringType.MOVE_METHOD: 1.5,
            RefactoringType.MOVE_CLASS: 3.0,
            RefactoringType.CHANGE_SIGNATURE: 2.5,
            RefactoringType.INLINE_METHOD: 1.0,
        }.get(refactoring_type, 1.0)
        
        # Scale based on number of affected files and usages
        file_factor = min(num_files * 0.2, 2.0)  # Cap at 2 hours for file complexity
        usage_factor = min(num_usages * 0.1, 3.0)  # Cap at 3 hours for usage complexity
        
        total_effort = base_effort + file_factor + usage_factor
        
        return round(total_effort, 1)
    
    def _calculate_confidence_score(
        self,
        refactoring_type: RefactoringType,
        impact_level: ImpactLevel,
        risk_factors: List[str]
    ) -> float:
        """Calculate confidence score for the refactoring (0.0 to 1.0)"""
        
        base_confidence = {
            RefactoringType.RENAME_FUNCTION: 0.9,
            RefactoringType.RENAME_CLASS: 0.8,
            RefactoringType.RENAME_VARIABLE: 0.95,
            RefactoringType.EXTRACT_METHOD: 0.7,
            RefactoringType.EXTRACT_CLASS: 0.6,
            RefactoringType.MOVE_METHOD: 0.65,
            RefactoringType.MOVE_CLASS: 0.55,
            RefactoringType.CHANGE_SIGNATURE: 0.5,
            RefactoringType.INLINE_METHOD: 0.75,
        }.get(refactoring_type, 0.6)
        
        # Reduce confidence based on impact level
        impact_penalty = {
            ImpactLevel.SAFE: 0.0,
            ImpactLevel.LOW: 0.05,
            ImpactLevel.MEDIUM: 0.15,
            ImpactLevel.HIGH: 0.25,
            ImpactLevel.CRITICAL: 0.4
        }.get(impact_level, 0.2)
        
        # Reduce confidence based on risk factors
        risk_penalty = min(len(risk_factors) * 0.1, 0.3)
        
        confidence = base_confidence - impact_penalty - risk_penalty
        return max(0.1, min(1.0, confidence))  # Clamp between 0.1 and 1.0
    
    def _generate_warnings(
        self,
        refactoring_type: RefactoringType,
        risk_factors: List[str],
        impact_level: ImpactLevel
    ) -> List[str]:
        """Generate warnings for the refactoring"""
        warnings = []
        
        if impact_level in [ImpactLevel.HIGH, ImpactLevel.CRITICAL]:
            warnings.append(f"High impact refactoring - {impact_level.value} risk level")
        
        if "Symbol is part of public API" in risk_factors:
            warnings.append("This symbol is part of the public API - breaking change")
        
        if "Symbol used by external libraries" in risk_factors:
            warnings.append("External libraries depend on this symbol")
        
        if "Symbol may be used dynamically" in risk_factors:
            warnings.append("Dynamic usage detected - may not be caught by static analysis")
        
        if refactoring_type == RefactoringType.CHANGE_SIGNATURE:
            warnings.append("Signature changes require careful review of all call sites")
        
        return warnings
    
    def _generate_recommendations(
        self,
        refactoring_type: RefactoringType,
        impact_level: ImpactLevel,
        risk_factors: List[str]
    ) -> List[str]:
        """Generate recommendations for safe refactoring"""
        recommendations = []
        
        if impact_level in [ImpactLevel.HIGH, ImpactLevel.CRITICAL]:
            recommendations.append("Run comprehensive tests before and after refactoring")
            recommendations.append("Consider breaking this into smaller, incremental changes")
        
        if "test" in str(risk_factors).lower():
            recommendations.append("Update test files to reflect the changes")
        
        if refactoring_type in [RefactoringType.RENAME_CLASS, RefactoringType.MOVE_CLASS]:
            recommendations.append("Check for string-based references (configuration, documentation)")
        
        if "Symbol is part of public API" in risk_factors:
            recommendations.append("Consider deprecation strategy for public API changes")
            recommendations.append("Update API documentation and version numbers")
        
        recommendations.append("Create a backup or use version control before applying changes")
        recommendations.append("Review all affected files manually before committing")
        
        return recommendations
    
    def validate_refactoring_safety(self, impact: RefactoringImpact) -> Dict[str, Any]:
        """Validate if a refactoring is safe to apply automatically"""
        
        is_safe = (
            impact.impact_level in [ImpactLevel.SAFE, ImpactLevel.LOW] and
            impact.confidence_score >= 0.8 and
            len(impact.warnings) == 0 and
            "Symbol is part of public API" not in impact.risk_factors
        )
        
        return {
            'is_safe': is_safe,
            'can_auto_apply': is_safe and impact.confidence_score >= 0.9,
            'requires_review': not is_safe or impact.confidence_score < 0.7,
            'blocking_factors': impact.warnings + [
                f for f in impact.risk_factors 
                if any(keyword in f.lower() for keyword in ['api', 'external', 'dynamic'])
            ]
        }
