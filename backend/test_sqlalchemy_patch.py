"""
Test if SQLAlchemy patch works for Python 3.14+ compatibility.
"""
import sys

print(f"Python version: {sys.version}")

try:
    # Try to import SQLAlchemy
    import sqlalchemy
    print("✓ SQLAlchemy imported successfully")
    
    # Try to import specific modules
    from sqlalchemy.orm import Session
    print("✓ SQLAlchemy.orm.Session imported successfully")
    
    # Try to create a simple class
    from sqlalchemy.ext.declarative import declarative_base
    Base = declarative_base()
    print("✓ SQLAlchemy declarative_base created successfully")
    
    print("\n✅ SQLAlchemy patch appears to be working!")
    
except Exception as e:
    print(f"\n✗ Error: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()