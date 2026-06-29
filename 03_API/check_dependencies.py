"""
Quick test script to verify SkillFlow API setup
Run this before starting the API to check all dependencies
"""

import sys
import importlib

def test_import(module_name, package_name=None):
    """Test if a module can be imported"""
    if package_name is None:
        package_name = module_name
    
    try:
        importlib.import_module(module_name)
        print(f"✓ {package_name}")
        return True
    except ImportError as e:
        print(f"✗ {package_name} - {str(e)}")
        return False

def main():
    print("=" * 50)
    print("SkillFlow API - Dependency Check")
    print("=" * 50)
    print()
    
    dependencies = [
        ("fastapi", "FastAPI"),
        ("uvicorn", "Uvicorn"),
        ("pydantic", "Pydantic"),
        ("motor", "Motor (MongoDB)"),
        ("pymongo", "PyMongo"),
        ("httpx", "HTTPX"),
        ("jwt", "PyJWT"),
        ("torch", "PyTorch"),
        ("transformers", "Transformers"),
        ("msal", "MSAL"),
        ("azure", "Azure SDK"),
    ]
    
    failed = []
    
    print("Checking Python packages...")
    print()
    
    for module, name in dependencies:
        if not test_import(module, name):
            failed.append(name)
    
    print()
    print("=" * 50)
    
    if failed:
        print(f"✗ {len(failed)} package(s) missing:")
        for pkg in failed:
            print(f"  - {pkg}")
        print()
        print("Run: pip install -r requirements.txt")
        return 1
    else:
        print("✓ All dependencies installed!")
        print()
        print("Next steps:")
        print("1. Configure .env file with your settings")
        print("2. Start MongoDB:")
        print("   docker run -d -p 27017:27017 mongo:latest")
        print("3. Run the API:")
        print("   python -m uvicorn app.main:app --reload")
        return 0

if __name__ == "__main__":
    sys.exit(main())
