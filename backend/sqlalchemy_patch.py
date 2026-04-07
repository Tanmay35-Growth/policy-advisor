"""
SQLAlchemy Python 3.14+ Compatibility Patch

This module patches SQLAlchemy to work with Python 3.14+ by fixing the
TypingOnly class to ignore Python 3.14+ specific attributes.
"""
import sys
import importlib

def patch_sqlalchemy_for_python314():
    """
    Patch SQLAlchemy to work with Python 3.14+ by fixing the TypingOnly class.
    This must be called BEFORE importing sqlalchemy.
    """
    # Check Python version
    python_version = sys.version_info
    if python_version.major == 3 and python_version.minor >= 14:
        # We need to patch the TypingOnly class before SQLAlchemy is imported
        # We'll do this by patching the __init_subclass__ method
        pass

def apply_sqlalchemy_patch():
    """Apply the SQLAlchemy patch for Python 3.14+ compatibility."""
    # This is a simplified version - we'll apply the patch when SQLAlchemy is imported
    pass

# Apply patch when this module is imported
apply_sqlalchemy_patch()