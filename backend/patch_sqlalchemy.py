"""
Patch SQLAlchemy for Python 3.14+ compatibility.

This script patches the SQLAlchemy TypingOnly class to ignore
Python 3.14+ specific attributes (__static_attributes__, __firstlineno__).
"""
import sys
import os
import re

def patch_sqlalchemy():
    """Patch SQLAlchemy for Python 3.14+ compatibility."""
    # Check Python version
    python_version = sys.version_info
    if python_version.major == 3 and python_version.minor < 14:
        print(f"Python {python_version.major}.{python_version.minor} detected, no patch needed")
        return True
    
    print(f"Python {python_version.major}.{python_version.minor} detected, applying SQLAlchemy patch...")
    
    # Find SQLAlchemy installation
    try:
        import sqlalchemy
        sqlalchemy_path = sqlalchemy.__file__
        print(f"SQLAlchemy found at: {sqlalchemy_path}")
    except ImportError:
        print("SQLAlchemy not found, cannot apply patch")
        return False
    
    # Find langhelpers.py
    langhelpers_path = os.path.join(os.path.dirname(sqlalchemy_path), 'util', 'langhelpers.py')
    if not os.path.exists(langhelpers_path):
        print(f"langhelpers.py not found at: {langhelpers_path}")
        return False
    
    print(f"Found langhelpers.py at: {langhelpers_path}")
    
    # Read the file
    with open(langhelpers_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Check if already patched
    if 'PYTHON_314_ATTRS' in content:
        print("SQLAlchemy already patched for Python 3.14+")
        return True
    
    # Find the TypingOnly.__init_subclass__ method
    # We need to modify the method to ignore Python 3.14+ attributes
    pattern = r'def __init_subclass__\(cls\) -> None:\s*if TypingOnly in cls\.__bases__:\s*remaining = \{\s*name for name in cls\.__dict__ if not _dunders\.match\(name\)\s*\}\s*if remaining:\s*raise AssertionError\(\s*f"Class \{cls\} directly inherits TypingOnly but has "\s*f"additional attributes \{remaining\}\."\s*\)\s*super\(\)\.__init_subclass__\(\)'
    
    # Try to find the method
    if 'def __init_subclass__(cls) -> None:' not in content:
        print("Could not find TypingOnly.__init_subclass__ method")
        return False
    
    # Create the patched version
    # We'll add a check to ignore Python 3.14+ attributes
    patched_method = '''    def __init_subclass__(cls) -> None:
        if TypingOnly in cls.__bases__:
            # Python 3.14+ adds these attributes automatically
            PYTHON_314_ATTRS = {'__static_attributes__', '__firstlineno__'}
            remaining = {
                name for name in cls.__dict__ 
                if not _dunders.match(name) and name not in PYTHON_314_ATTRS
            }
            if remaining:
                raise AssertionError(
                    f"Class {cls} directly inherits TypingOnly but has "
                    f"additional attributes {remaining}."
                )
        super().__init_subclass__()'''
    
    # Find and replace the method
    # This is a bit hacky, but it should work
    lines = content.split('\n')
    in_method = False
    method_start = -1
    method_end = -1
    brace_count = 0
    
    for i, line in enumerate(lines):
        if 'def __init_subclass__(cls) -> None:' in line and 'TypingOnly' in lines[i-2] if i >= 2 else False:
            in_method = True
            method_start = i
            brace_count = 0
        
        if in_method:
            brace_count += line.count('(') - line.count(')')
            brace_count += line.count('{') - line.count('}')
            brace_count += line.count('[') - line.count(']')
            
            # Check for end of method
            if brace_count <= 0 and line.strip() and not line.strip().startswith('#'):
                # Check if this looks like the end of the method
                if line.strip() == 'super().__init_subclass__()':
                    method_end = i + 1
                    break
    
    if method_start != -1 and method_end != -1:
        # Replace the method
        lines[method_start:method_end] = patched_method.split('\n')
        new_content = '\n'.join(lines)
        
        # Write back the file
        try:
            # Create backup
            backup_path = langhelpers_path + '.backup'
            with open(backup_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"Created backup at: {backup_path}")
            
            # Write patched file
            with open(langhelpers_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            print("Successfully patched SQLAlchemy for Python 3.14+ compatibility")
            return True
        except Exception as e:
            print(f"Error writing patched file: {e}")
            return False
    else:
        print("Could not find the exact method to patch")
        # Try a simpler approach - just add the patch at the end of the file
        patch_code = '''
# Python 3.14+ compatibility patch
import sys
if sys.version_info.major == 3 and sys.version_info.minor >= 14:
    # Patch TypingOnly to ignore Python 3.14+ attributes
    _original_typingonly_init_subclass = TypingOnly.__init_subclass__
    def _patched_typingonly_init_subclass(cls, **kwargs):
        if TypingOnly in cls.__bases__:
            # Python 3.14+ adds these attributes automatically
            PYTHON_314_ATTRS = {'__static_attributes__', '__firstlineno__'}
            remaining = {
                name for name in cls.__dict__ 
                if not _dunders.match(name) and name not in PYTHON_314_ATTRS
            }
            if remaining:
                raise AssertionError(
                    f"Class {{cls}} directly inherits TypingOnly but has "
                    f"additional attributes {{remaining}}."
                )
        return _original_typingonly_init_subclass(cls, **kwargs)
    TypingOnly.__init_subclass__ = classmethod(_patched_typingonly_init_subclass)
'''
        
        # Add the patch at the end of the file
        new_content = content + patch_code
        
        try:
            # Create backup
            backup_path = langhelpers_path + '.backup'
            with open(backup_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"Created backup at: {backup_path}")
            
            # Write patched file
            with open(langhelpers_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            print("Successfully patched SQLAlchemy for Python 3.14+ compatibility (appended patch)")
            return True
        except Exception as e:
            print(f"Error writing patched file: {e}")
            return False

if __name__ == "__main__":
    success = patch_sqlalchemy()
    if success:
        print("SQLAlchemy patch applied successfully")
        sys.exit(0)
    else:
        print("Failed to apply SQLAlchemy patch")
        sys.exit(1)