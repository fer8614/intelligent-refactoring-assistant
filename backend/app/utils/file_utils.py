"""
File utility functions for the Intelligent Refactoring Assistant
"""

import os
import mimetypes
from pathlib import Path
from typing import List, Optional, Tuple
import logging

logger = logging.getLogger(__name__)


def is_text_file(file_path: str) -> bool:
    """Check if a file is a text file"""
    try:
        mime_type, _ = mimetypes.guess_type(file_path)
        if mime_type and mime_type.startswith('text'):
            return True
        
        # Check common code file extensions
        code_extensions = {
            '.py', '.js', '.ts', '.jsx', '.tsx', '.java', '.cpp', '.c', '.h',
            '.cs', '.go', '.rs', '.php', '.rb', '.swift', '.kt', '.scala',
            '.html', '.css', '.scss', '.json', '.xml', '.yaml', '.yml',
            '.md', '.txt', '.cfg', '.ini', '.conf'
        }
        
        extension = Path(file_path).suffix.lower()
        return extension in code_extensions
    
    except Exception:
        return False


def get_file_encoding(file_path: str) -> str:
    """Detect file encoding"""
    try:
        import chardet
        with open(file_path, 'rb') as f:
            raw_data = f.read(10000)  # Read first 10KB
            result = chardet.detect(raw_data)
            return result.get('encoding', 'utf-8') or 'utf-8'
    except ImportError:
        # Fallback if chardet is not available
        return 'utf-8'
    except Exception:
        return 'utf-8'


def read_file_safely(file_path: str) -> Optional[str]:
    """Safely read a file with encoding detection"""
    try:
        encoding = get_file_encoding(file_path)
        with open(file_path, 'r', encoding=encoding) as f:
            return f.read()
    except UnicodeDecodeError:
        # Try with different encodings
        encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    return f.read()
            except UnicodeDecodeError:
                continue
        logger.warning(f"Could not decode file: {file_path}")
        return None
    except Exception as e:
        logger.error(f"Error reading file {file_path}: {e}")
        return None


def get_file_stats(file_path: str) -> dict:
    """Get file statistics"""
    try:
        stat = os.stat(file_path)
        return {
            'size': stat.st_size,
            'modified': stat.st_mtime,
            'created': stat.st_ctime,
            'is_file': os.path.isfile(file_path),
            'is_dir': os.path.isdir(file_path),
            'extension': Path(file_path).suffix.lower(),
            'name': Path(file_path).name,
        }
    except Exception as e:
        logger.error(f"Error getting stats for {file_path}: {e}")
        return {}


def find_files_by_pattern(
    root_path: str,
    patterns: List[str],
    exclude_patterns: Optional[List[str]] = None,
    max_depth: Optional[int] = None
) -> List[str]:
    """Find files matching patterns"""
    import fnmatch
    
    found_files = []
    exclude_patterns = exclude_patterns or []
    
    for root, dirs, files in os.walk(root_path):
        # Calculate current depth
        if max_depth is not None:
            depth = root[len(root_path):].count(os.sep)
            if depth >= max_depth:
                dirs[:] = []  # Don't recurse deeper
        
        # Filter out excluded directories
        dirs[:] = [d for d in dirs if not any(
            fnmatch.fnmatch(d, pattern) for pattern in exclude_patterns
        )]
        
        for file in files:
            file_path = os.path.join(root, file)
            
            # Check if file matches any exclude pattern
            if any(fnmatch.fnmatch(file, pattern) for pattern in exclude_patterns):
                continue
            
            # Check if file matches any include pattern
            if any(fnmatch.fnmatch(file, pattern) for pattern in patterns):
                found_files.append(file_path)
    
    return found_files


def create_backup(file_path: str) -> str:
    """Create a backup of a file"""
    backup_path = f"{file_path}.backup"
    counter = 1
    
    while os.path.exists(backup_path):
        backup_path = f"{file_path}.backup.{counter}"
        counter += 1
    
    try:
        import shutil
        shutil.copy2(file_path, backup_path)
        return backup_path
    except Exception as e:
        logger.error(f"Error creating backup for {file_path}: {e}")
        raise


def validate_file_path(file_path: str) -> Tuple[bool, str]:
    """Validate if a file path is safe and accessible"""
    try:
        # Convert to absolute path
        abs_path = os.path.abspath(file_path)
        
        # Check if path exists
        if not os.path.exists(abs_path):
            return False, f"Path does not exist: {abs_path}"
        
        # Check if it's a file
        if not os.path.isfile(abs_path):
            return False, f"Path is not a file: {abs_path}"
        
        # Check if readable
        if not os.access(abs_path, os.R_OK):
            return False, f"File is not readable: {abs_path}"
        
        # Check file size (prevent very large files)
        max_size = 10 * 1024 * 1024  # 10MB
        if os.path.getsize(abs_path) > max_size:
            return False, f"File too large (>10MB): {abs_path}"
        
        return True, abs_path
    
    except Exception as e:
        return False, f"Error validating path: {e}"


def get_project_structure(root_path: str, max_depth: int = 3) -> dict:
    """Get a simplified project structure"""
    structure = {}
    
    try:
        for root, dirs, files in os.walk(root_path):
            # Calculate relative path and depth
            rel_path = os.path.relpath(root, root_path)
            depth = rel_path.count(os.sep) if rel_path != '.' else 0
            
            if depth >= max_depth:
                dirs[:] = []  # Don't recurse deeper
                continue
            
            # Filter out common ignore directories
            ignore_dirs = {'.git', '__pycache__', 'node_modules', '.pytest_cache', 'venv', 'env'}
            dirs[:] = [d for d in dirs if d not in ignore_dirs]
            
            # Add directory info
            if rel_path == '.':
                current_level = structure
            else:
                path_parts = rel_path.split(os.sep)
                current_level = structure
                for part in path_parts:
                    if part not in current_level:
                        current_level[part] = {}
                    current_level = current_level[part]
            
            # Add files (limit to important ones)
            important_files = []
            for file in files:
                if (file.startswith('.') and file not in {'.gitignore', '.env.example'}) or \
                   file.endswith(('.pyc', '.pyo', '.pyd', '.so', '.dll')):
                    continue
                important_files.append(file)
            
            if important_files:
                current_level['__files__'] = important_files[:20]  # Limit files shown
    
    except Exception as e:
        logger.error(f"Error getting project structure: {e}")
    
    return structure
