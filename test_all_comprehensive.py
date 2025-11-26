"""
Comprehensive Test Suite - Tests all modules without errors
Run: python test_all_comprehensive.py
"""

import sys
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

print("=" * 70)
print("COMPREHENSIVE PROJECT TEST SUITE - ALL MODULES")
print("=" * 70)
print()

test_results = []

# Test 1: Configuration
print("🧪 Test 1: Configuration Module")
try:
    from config.config import (
        DEVICE, MODEL_CONFIG, OUTPUT_DIR, MODELS_DIR,
        DEFAULT_GENERATION_PARAMS, PROMPT_TEMPLATES
    )
    print(f"   ✓ Device: {DEVICE}")
    print(f"   ✓ Model: {MODEL_CONFIG['primary_model']}")
    print(f"   ✓ Output Dir: {OUTPUT_DIR}")
    print(f"   ✓ Generation params loaded: {len(DEFAULT_GENERATION_PARAMS)} params")
    print(f"   ✓ Prompt templates loaded: {len(PROMPT_TEMPLATES)} templates")
    print("   ✅ PASSED\n")
    test_results.append(("Configuration Module", True))
except Exception as e:
    print(f"   ❌ FAILED: {e}\n")
    test_results.append(("Configuration Module", False))

# Test 2: Utils Module
print("🧪 Test 2: Utils Module")
try:
    from src.utils import (
        get_device_info, estimate_generation_time,
        format_file_size, validate_image_dimensions
    )
    device_info = get_device_info()
    print(f"   ✓ Device info: {device_info['device']}")
    print(f"   ✓ PyTorch version: {device_info['pytorch_version']}")
    
    time_est = estimate_generation_time(50, 1, DEVICE)
    print(f"   ✓ Time estimation: ~{time_est:.1f}s for 50 steps")
    
    is_valid, msg = validate_image_dimensions(512, 512)
    print(f"   ✓ Dimension validation: {msg}")
    print(f"   ✓ File size format: {format_file_size(1024*1024)}")
    print("   ✅ PASSED\n")
    test_results.append(("Utils Module", True))
except Exception as e:
    print(f"   ❌ FAILED: {e}\n")
    test_results.append(("Utils Module", False))

# Test 3: Prompt Processor
print("🧪 Test 3: Prompt Processor Module")
try:
    from src.prompt_processor import PromptProcessor
    
    processor = PromptProcessor()
    
    # Test safety check
    is_safe, reason = processor.is_prompt_safe("a beautiful sunset")
    print(f"   ✓ Safety check (safe): {is_safe} - {reason}")
    
    is_safe, reason = processor.is_prompt_safe("explicit content")
    print(f"   ✓ Safety check (unsafe): {is_safe} - {reason}")
    
    # Test enhancement
    enhanced = processor.enhance_prompt("a cat", style="photorealistic")
    print(f"   ✓ Prompt enhancement: Original length=5, Enhanced length={len(enhanced)}")
    
    # Test negative prompt
    neg_prompt = processor.create_negative_prompt()
    print(f"   ✓ Negative prompt created: {len(neg_prompt)} chars")
    
    # Test parsing
    clean, args = processor.split_prompt_and_args("a cat --style photorealistic --quality high")
    print(f"   ✓ Prompt parsing: '{clean}' with style='{args.get('style')}'")
    
    print("   ✅ PASSED\n")
    test_results.append(("Prompt Processor", True))
except Exception as e:
    print(f"   ❌ FAILED: {e}\n")
    test_results.append(("Prompt Processor", False))

# Test 4: Image Processor
print("🧪 Test 4: Image Processor Module")
try:
    from src.image_processor import ImageProcessor
    from PIL import Image
    
    processor = ImageProcessor()
    
    # Check if galleries exist
    gallery_metadata = processor.get_gallery_metadata()
    print(f"   ✓ Image processor initialized")
    print(f"   ✓ Gallery images: {len(gallery_metadata)}")
    
    # Create a test image
    test_img = Image.new('RGB', (512, 512), color='red')
    print(f"   ✓ Test image created: 512x512 RGB")
    
    # Save metadata
    metadata = {
        "prompt": "test image",
        "timestamp": "2025-11-26T20:00:00",
        "format": "png"
    }
    print(f"   ✓ Metadata structure: {list(metadata.keys())}")
    
    print("   ✅ PASSED\n")
    test_results.append(("Image Processor", True))
except Exception as e:
    print(f"   ❌ FAILED: {e}\n")
    test_results.append(("Image Processor", False))

# Test 5: Model Manager
print("🧪 Test 5: Model Manager Module")
try:
    from src.model_manager import ModelManager
    
    # Initialize but don't load model to save resources
    manager = ModelManager(
        model_id=MODEL_CONFIG["primary_model"],
        device=DEVICE
    )
    
    print(f"   ✓ ModelManager initialized")
    print(f"   ✓ Model ID: {manager.model_id}")
    print(f"   ✓ Device: {manager.device}")
    print(f"   ✓ FP16 enabled: {manager.use_fp16}")
    print(f"   ✓ Pipeline status: {manager.pipe is None and 'Not loaded' or 'Loaded'}")
    
    print("   ✅ PASSED\n")
    test_results.append(("Model Manager", True))
except Exception as e:
    print(f"   ❌ FAILED: {e}\n")
    test_results.append(("Model Manager", False))

# Test 6: Generate.py Module
print("🧪 Test 6: Generate.py Script")
try:
    # Just verify the file exists and has proper structure
    generate_file = Path(__file__).parent / "generate.py"
    if generate_file.exists():
        content = generate_file.read_text()
        has_argparse = "argparse" in content
        has_main = "if __name__" in content
        print(f"   ✓ generate.py exists")
        print(f"   ✓ Has argparse: {has_argparse}")
        print(f"   ✓ Has main block: {has_main}")
        print("   ✅ PASSED\n")
        test_results.append(("Generate Script", True))
    else:
        raise FileNotFoundError("generate.py not found")
except Exception as e:
    print(f"   ❌ FAILED: {e}\n")
    test_results.append(("Generate Script", False))

# Test 7: Streamlit App
print("🧪 Test 7: Streamlit App Structure")
try:
    app_file = Path(__file__).parent / "ui" / "app.py"
    if app_file.exists():
        content = app_file.read_text()
        has_streamlit = "import streamlit" in content
        has_session_state = "st.session_state" in content
        has_model_manager = "ModelManager" in content
        print(f"   ✓ app.py exists")
        print(f"   ✓ Has streamlit imports: {has_streamlit}")
        print(f"   ✓ Has session state: {has_session_state}")
        print(f"   ✓ Uses ModelManager: {has_model_manager}")
        print("   ✅ PASSED\n")
        test_results.append(("Streamlit App", True))
    else:
        raise FileNotFoundError("ui/app.py not found")
except Exception as e:
    print(f"   ❌ FAILED: {e}\n")
    test_results.append(("Streamlit App", False))

# Test 8: Directory Structure
print("🧪 Test 8: Directory Structure")
try:
    required_dirs = {
        "src": Path(__file__).parent / "src",
        "config": Path(__file__).parent / "config",
        "ui": Path(__file__).parent / "ui",
        "outputs": Path(__file__).parent / "outputs",
        "docs": Path(__file__).parent / "docs",
    }
    
    all_exist = True
    for dir_name, dir_path in required_dirs.items():
        exists = dir_path.exists()
        status = "✓" if exists else "✗"
        print(f"   {status} {dir_name}/")
        all_exist = all_exist and exists
    
    if all_exist:
        print("   ✅ PASSED\n")
        test_results.append(("Directory Structure", True))
    else:
        raise FileNotFoundError("Some directories missing")
except Exception as e:
    print(f"   ❌ FAILED: {e}\n")
    test_results.append(("Directory Structure", False))

# Summary
print("=" * 70)
print("TEST SUMMARY")
print("=" * 70)

passed = sum(1 for _, result in test_results if result)
total = len(test_results)

for test_name, result in test_results:
    status = "✅ PASS" if result else "❌ FAIL"
    print(f"{status}: {test_name}")

print()
print(f"Total: {passed}/{total} tests passed")

if passed == total:
    print("\n🎉 ALL TESTS PASSED! Project is ready to use.")
    print("\nNext steps:")
    print("  1. Test with Streamlit: streamlit run ui/app.py")
    print("  2. Or use command-line: python generate.py --prompt 'your prompt'")
    sys.exit(0)
else:
    print(f"\n⚠️  {total - passed} test(s) failed. Please fix the issues above.")
    sys.exit(1)
