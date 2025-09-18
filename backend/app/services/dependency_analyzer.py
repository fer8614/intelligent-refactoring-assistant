"""
Dependency Analyzer Service
Analyzes dependencies and relationships between files in a project
"""

import ast
import os
import re
from typing import Dict, List, Set, Optional, Tuple, Any
from pathlib import Path
import logging
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)

class DependencyType(Enum):
    IMPORT = "import"
    FUNCTION_CALL = "function_call"
    CLASS_INHERITANCE = "class_inheritance"
    VARIABLE_REFERENCE = "variable_reference"
    MODULE_REFERENCE = "module_reference"

@dataclass
class Dependency:
    source_file: str
    target_file: str
    dependency_type: DependencyType
    source_line: int
    target_symbol: str
    context: str

@dataclass
class Symbol:
    name: str
    type: str  # function, class, variable, constant
    file_path: str
    line_number: int
    scope: str
    signature: Optional[str] = None
    docstring: Optional[str] = None

class DependencyAnalyzer:
    """Analyzes dependencies and relationships between files in a project"""
    
    def __init__(self):
        self.dependencies: List[Dependency] = []
        self.symbols: Dict[str, List[Symbol]] = {}  # file_path -> symbols
        self.file_imports: Dict[str, Set[str]] = {}  # file_path -> imported modules
        self.supported_extensions = {'.py', '.js', '.ts', '.jsx', '.tsx', '.java', '.cpp', '.c', '.cs'}
        
    def analyze_project(self, project_path: str) -> Dict[str, Any]:
        """Analyze entire project for dependencies and symbols"""
        logger.info(f"Starting dependency analysis for project: {project_path}")
        
        project_path = Path(project_path)
        if not project_path.exists():
            raise ValueError(f"Project path does not exist: {project_path}")
        
        # Reset state
        self.dependencies.clear()
        self.symbols.clear()
        self.file_imports.clear()
        
        # Find all source files
        source_files = self._find_source_files(project_path)
        logger.info(f"Found {len(source_files)} source files")
        
        # First pass: Extract symbols from each file
        for file_path in source_files:
            try:
                self._extract_symbols(file_path)
            except Exception as e:
                logger.warning(f"Failed to extract symbols from {file_path}: {e}")
        
        # Second pass: Analyze dependencies
        for file_path in source_files:
            try:
                self._analyze_file_dependencies(file_path)
            except Exception as e:
                logger.warning(f"Failed to analyze dependencies for {file_path}: {e}")
        
        # Build dependency graph
        dependency_graph = self._build_dependency_graph()
        
        return {
            'project_path': str(project_path),
            'total_files': len(source_files),
            'total_symbols': sum(len(symbols) for symbols in self.symbols.values()),
            'total_dependencies': len(self.dependencies),
            'dependency_graph': dependency_graph,
            'symbols_by_file': {str(k): [self._symbol_to_dict(s) for s in v] 
                              for k, v in self.symbols.items()},
            'file_imports': {str(k): list(v) for k, v in self.file_imports.items()}
        }
    
    def _find_source_files(self, project_path: Path) -> List[Path]:
        """Find all source code files in the project"""
        source_files = []
        
        # Common directories to exclude
        exclude_dirs = {
            'node_modules', '.git', '__pycache__', '.pytest_cache',
            'venv', 'env', '.env', 'dist', 'build', 'target',
            '.vscode', '.idea', 'coverage', '.coverage'
        }
        
        for root, dirs, files in os.walk(project_path):
            # Remove excluded directories
            dirs[:] = [d for d in dirs if d not in exclude_dirs]
            
            for file in files:
                file_path = Path(root) / file
                if file_path.suffix in self.supported_extensions:
                    source_files.append(file_path)
        
        return source_files
    
    def _extract_symbols(self, file_path: Path):
        """Extract symbols (functions, classes, variables) from a file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            logger.warning(f"Could not read file {file_path}: {e}")
            return
        
        file_symbols = []
        
        if file_path.suffix == '.py':
            file_symbols = self._extract_python_symbols(file_path, content)
        elif file_path.suffix in {'.js', '.ts', '.jsx', '.tsx'}:
            file_symbols = self._extract_javascript_symbols(file_path, content)
        elif file_path.suffix == '.java':
            file_symbols = self._extract_java_symbols(file_path, content)
        
        self.symbols[str(file_path)] = file_symbols
    
    def _extract_python_symbols(self, file_path: Path, content: str) -> List[Symbol]:
        """Extract symbols from Python file using AST"""
        symbols = []
        
        try:
            tree = ast.parse(content)
        except SyntaxError as e:
            logger.warning(f"Syntax error in {file_path}: {e}")
            return symbols
        
        class SymbolVisitor(ast.NodeVisitor):
            def __init__(self):
                self.scope_stack = ['module']
            
            def visit_FunctionDef(self, node):
                scope = '.'.join(self.scope_stack)
                signature = self._get_function_signature(node)
                docstring = ast.get_docstring(node)
                
                symbol = Symbol(
                    name=node.name,
                    type='function',
                    file_path=str(file_path),
                    line_number=node.lineno,
                    scope=scope,
                    signature=signature,
                    docstring=docstring
                )
                symbols.append(symbol)
                
                self.scope_stack.append(node.name)
                self.generic_visit(node)
                self.scope_stack.pop()
            
            def visit_AsyncFunctionDef(self, node):
                self.visit_FunctionDef(node)  # Same logic for async functions
            
            def visit_ClassDef(self, node):
                scope = '.'.join(self.scope_stack)
                docstring = ast.get_docstring(node)
                
                symbol = Symbol(
                    name=node.name,
                    type='class',
                    file_path=str(file_path),
                    line_number=node.lineno,
                    scope=scope,
                    docstring=docstring
                )
                symbols.append(symbol)
                
                self.scope_stack.append(node.name)
                self.generic_visit(node)
                self.scope_stack.pop()
            
            def visit_Assign(self, node):
                # Extract variable assignments at module level
                if len(self.scope_stack) == 1:  # Module level
                    for target in node.targets:
                        if isinstance(target, ast.Name):
                            symbol = Symbol(
                                name=target.id,
                                type='variable',
                                file_path=str(file_path),
                                line_number=node.lineno,
                                scope='module'
                            )
                            symbols.append(symbol)
                
                self.generic_visit(node)
            
            def _get_function_signature(self, node):
                args = []
                for arg in node.args.args:
                    args.append(arg.arg)
                return f"{node.name}({', '.join(args)})"
        
        visitor = SymbolVisitor()
        visitor.visit(tree)
        
        return symbols
    
    def _extract_javascript_symbols(self, file_path: Path, content: str) -> List[Symbol]:
        """Extract symbols from JavaScript/TypeScript file using regex patterns"""
        symbols = []
        lines = content.split('\n')
        
        # Patterns for different symbol types
        patterns = {
            'function': [
                r'function\s+(\w+)\s*\(',
                r'const\s+(\w+)\s*=\s*\(',
                r'let\s+(\w+)\s*=\s*\(',
                r'var\s+(\w+)\s*=\s*\(',
                r'(\w+)\s*:\s*function\s*\(',
                r'async\s+function\s+(\w+)\s*\('
            ],
            'class': [
                r'class\s+(\w+)',
                r'interface\s+(\w+)',
                r'type\s+(\w+)\s*='
            ],
            'variable': [
                r'const\s+(\w+)\s*=',
                r'let\s+(\w+)\s*=',
                r'var\s+(\w+)\s*='
            ]
        }
        
        for line_num, line in enumerate(lines, 1):
            line = line.strip()
            if not line or line.startswith('//'):
                continue
            
            for symbol_type, type_patterns in patterns.items():
                for pattern in type_patterns:
                    match = re.search(pattern, line)
                    if match:
                        symbol_name = match.group(1)
                        symbol = Symbol(
                            name=symbol_name,
                            type=symbol_type,
                            file_path=str(file_path),
                            line_number=line_num,
                            scope='module'
                        )
                        symbols.append(symbol)
                        break
        
        return symbols
    
    def _extract_java_symbols(self, file_path: Path, content: str) -> List[Symbol]:
        """Extract symbols from Java file using regex patterns"""
        symbols = []
        lines = content.split('\n')
        
        patterns = {
            'class': [
                r'public\s+class\s+(\w+)',
                r'class\s+(\w+)',
                r'interface\s+(\w+)',
                r'enum\s+(\w+)'
            ],
            'function': [
                r'public\s+\w+\s+(\w+)\s*\(',
                r'private\s+\w+\s+(\w+)\s*\(',
                r'protected\s+\w+\s+(\w+)\s*\(',
                r'static\s+\w+\s+(\w+)\s*\('
            ],
            'variable': [
                r'public\s+\w+\s+(\w+)\s*[=;]',
                r'private\s+\w+\s+(\w+)\s*[=;]',
                r'protected\s+\w+\s+(\w+)\s*[=;]'
            ]
        }
        
        for line_num, line in enumerate(lines, 1):
            line = line.strip()
            if not line or line.startswith('//'):
                continue
            
            for symbol_type, type_patterns in patterns.items():
                for pattern in type_patterns:
                    match = re.search(pattern, line)
                    if match:
                        symbol_name = match.group(1)
                        symbol = Symbol(
                            name=symbol_name,
                            type=symbol_type,
                            file_path=str(file_path),
                            line_number=line_num,
                            scope='class'
                        )
                        symbols.append(symbol)
                        break
        
        return symbols
    
    def _analyze_file_dependencies(self, file_path: Path):
        """Analyze dependencies for a specific file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            logger.warning(f"Could not read file {file_path}: {e}")
            return
        
        if file_path.suffix == '.py':
            self._analyze_python_dependencies(file_path, content)
        elif file_path.suffix in {'.js', '.ts', '.jsx', '.tsx'}:
            self._analyze_javascript_dependencies(file_path, content)
        elif file_path.suffix == '.java':
            self._analyze_java_dependencies(file_path, content)
    
    def _analyze_python_dependencies(self, file_path: Path, content: str):
        """Analyze Python file dependencies"""
        try:
            tree = ast.parse(content)
        except SyntaxError:
            return
        
        imports = set()
        
        class DependencyVisitor(ast.NodeVisitor):
            def visit_Import(self, node):
                for alias in node.names:
                    imports.add(alias.name)
            
            def visit_ImportFrom(self, node):
                if node.module:
                    imports.add(node.module)
                    for alias in node.names:
                        imports.add(f"{node.module}.{alias.name}")
        
        visitor = DependencyVisitor()
        visitor.visit(tree)
        
        self.file_imports[str(file_path)] = imports
        
        # Create dependency objects
        for imported_module in imports:
            dependency = Dependency(
                source_file=str(file_path),
                target_file=imported_module,
                dependency_type=DependencyType.IMPORT,
                source_line=1,  # Would need more sophisticated parsing for exact line
                target_symbol=imported_module,
                context="import"
            )
            self.dependencies.append(dependency)
    
    def _analyze_javascript_dependencies(self, file_path: Path, content: str):
        """Analyze JavaScript/TypeScript dependencies"""
        imports = set()
        lines = content.split('\n')
        
        import_patterns = [
            r'import\s+.*\s+from\s+[\'"]([^\'"]+)[\'"]',
            r'import\s+[\'"]([^\'"]+)[\'"]',
            r'require\s*\(\s*[\'"]([^\'"]+)[\'"]\s*\)',
            r'import\s*\(\s*[\'"]([^\'"]+)[\'"]\s*\)'
        ]
        
        for line_num, line in enumerate(lines, 1):
            for pattern in import_patterns:
                matches = re.findall(pattern, line)
                for match in matches:
                    imports.add(match)
                    dependency = Dependency(
                        source_file=str(file_path),
                        target_file=match,
                        dependency_type=DependencyType.IMPORT,
                        source_line=line_num,
                        target_symbol=match,
                        context=line.strip()
                    )
                    self.dependencies.append(dependency)
        
        self.file_imports[str(file_path)] = imports
    
    def _analyze_java_dependencies(self, file_path: Path, content: str):
        """Analyze Java dependencies"""
        imports = set()
        lines = content.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            line = line.strip()
            if line.startswith('import '):
                match = re.search(r'import\s+([^;]+);', line)
                if match:
                    imported_class = match.group(1)
                    imports.add(imported_class)
                    dependency = Dependency(
                        source_file=str(file_path),
                        target_file=imported_class,
                        dependency_type=DependencyType.IMPORT,
                        source_line=line_num,
                        target_symbol=imported_class,
                        context=line
                    )
                    self.dependencies.append(dependency)
        
        self.file_imports[str(file_path)] = imports
    
    def _build_dependency_graph(self) -> Dict[str, Any]:
        """Build a dependency graph from analyzed dependencies"""
        graph = {
            'nodes': [],
            'edges': [],
            'clusters': []
        }
        
        # Add nodes (files)
        all_files = set()
        for dep in self.dependencies:
            all_files.add(dep.source_file)
            all_files.add(dep.target_file)
        
        for file_path in all_files:
            graph['nodes'].append({
                'id': file_path,
                'label': Path(file_path).name,
                'type': 'file',
                'symbols_count': len(self.symbols.get(file_path, []))
            })
        
        # Add edges (dependencies)
        for dep in self.dependencies:
            graph['edges'].append({
                'source': dep.source_file,
                'target': dep.target_file,
                'type': dep.dependency_type.value,
                'weight': 1
            })
        
        return graph
    
    def get_file_dependencies(self, file_path: str) -> List[str]:
        """Get all files that depend on the given file"""
        dependents = []
        for dep in self.dependencies:
            if dep.target_file == file_path:
                dependents.append(dep.source_file)
        return list(set(dependents))
    
    def get_file_imports(self, file_path: str) -> List[str]:
        """Get all files imported by the given file"""
        imports = []
        for dep in self.dependencies:
            if dep.source_file == file_path:
                imports.append(dep.target_file)
        return list(set(imports))
    
    def _symbol_to_dict(self, symbol: Symbol) -> Dict[str, Any]:
        """Convert Symbol to dictionary"""
        return {
            'name': symbol.name,
            'type': symbol.type,
            'file_path': symbol.file_path,
            'line_number': symbol.line_number,
            'scope': symbol.scope,
            'signature': symbol.signature,
            'docstring': symbol.docstring
        }
    
    def find_symbol_usages(self, symbol_name: str, file_path: str) -> List[Dict[str, Any]]:
        """Find all usages of a symbol across the project"""
        usages = []
        
        # This would require more sophisticated analysis
        # For now, return basic information
        for dep in self.dependencies:
            if symbol_name in dep.target_symbol:
                usages.append({
                    'file': dep.source_file,
                    'line': dep.source_line,
                    'context': dep.context,
                    'type': dep.dependency_type.value
                })
        
        return usages
