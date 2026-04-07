"""
SQLAlchemy Monkey Patch for Python 3.14+ Compatibility

This module must be imported BEFORE sqlalchemy is imported anywhere.
It patches the TypingOnly class to ignore Python 3.14+ specific attributes.
"""
import sys

# Check if we're on Python 3.14+
python_version = sys.version_info
if python_version.major == 3 and python_version.minor >= 14:
    print("Python 3.14+ detected, applying SQLAlchemy compatibility patch...")
    
    # We need to patch the TypingOnly class before SQLAlchemy is imported
    # We'll do this by creating a custom import hook
    
    # First, let's try to import sqlalchemy.util.langhelpers and patch it
    try:
        # Import the module that contains TypingOnly
        import sqlalchemy.util.langhelpers as langhelpers_module
        
        # Save the original __init_subclass__ method
        original_init_subclass = langhelpers_module.TypingOnly.__init_subclass__
        
        # Create a patched version
        def patched_init_subclass(cls, **kwargs):
            # Get the class dictionary
            cls_dict = cls.__dict__
            
            # Check if the only extra attributes are Python 3.14+ ones
            python_314_attrs = {'__static_attributes__', '__firstlineno__'}
            extra_attrs = set(cls_dict.keys()) - {'__module__', '__doc__', '__qualname__'}
            
            # If the only extra attributes are Python 3.14 ones, skip the check
            if extra_attrs.issubset(python_314_attrs):
                # Skip the assertion check for Python 3.14+ attributes
                # Call the parent's __init_subclass__ directly
                return super(langhelpers_module.TypingOnly, cls).__init_subclass__(**kwargs)
            else:
                # Use the original check for other attributes
                return original_init_subclass(cls, **kwargs)
        
        # Apply the patch
        langhelpers_module.TypingOnly.__init_subclass__ = classmethod(patched_init_subclass)
        
        print("SQLAlchemy TypingOnly class patched for Python 3.14+ compatibility")
        
    except ImportError as e:
        print(f"Warning: Could not import sqlalchemy.util.langhelpers: {e}")
        print("SQLAlchemy patch may not be applied correctly")
    except Exception as e:
        print(f"Error applying SQLAlchemy patch: {e}")
else:
    print(f"Python {python_version.major}.{python_version.minor} detected, no patch needed")