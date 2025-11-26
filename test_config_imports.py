"""
Quick Test 1: Configuration & Imports
Run: python test_config_imports.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

print("=" * 60)
print("QUICK TEST 1: Configuration & Imports")
print("=" * 60)

# Test 1: Config loading
print("\n✓ Test 1: Loading configuration...")
try:
    from config.config import DEVICE, MODEL_CONFIG, OUTPUT_DIR, DEFAULT_GENERATION_PARAMS
    print(f"  Device: {DEVICE}")
    print(f"  Model: {MODEL_CONFIG['primary_model']}")
    print(f"  Output: {OUTPUT_DIR}")
    print("  ✅ Configuration loaded successfully!")
except Exception as e:
    print(f"  ❌ Config failed: {e}")
    sys.exit(1)

# Test 2: Module imports
print("\n✓ Test 2: Importing custom modules...")
try:
    from src.prompt_processor import PromptProcessor
    print("  ✓ PromptProcessor")
    from src.image_processor import ImageProcessor
    print("  ✓ ImageProcessor")
    from src.model_manager import ModelManager
    print("  ✓ ModelManager")
    print("  ✅ All modules imported successfully!")
except Exception as e:
    print(f"  ❌ Import failed: {e}")
    sys.exit(1)

# Test 3: Dependency checks
print("\n✓ Test 3: Checking dependencies...")
packages = [
    ('torch', 'PyTorch'),
    ('PIL', 'Pillow'),
    ('numpy', 'NumPy'),
]
all_good = True
for module, name in packages:
    try:
        __import__(module)
        print(f"  ✓ {name}")
    except ImportError:
        print(f"  ✗ {name} - NOT INSTALLED")
        all_good = False

if not all_good:
    print("\n  ❌ Missing dependencies! Run: pip install -r requirements.txt")
    sys.exit(1)

print("  ✅ All dependencies present!")

print("\n" + "=" * 60)
print("✅ QUICK TEST 1 PASSED - Ready to continue!")
print("=" * 60)
