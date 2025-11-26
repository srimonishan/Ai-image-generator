# 🧪 Testing Guide - AI Image Generator

## Testing Overview

This guide shows you how to test every component of the AI Image Generator.

---

## 1️⃣ SETUP VALIDATION TEST

### Quick Setup Check
```bash
cd /run/media/monishan/hdd/Ml\ intern
python test_setup.py
```

**What it checks:**
- ✅ Directory structure
- ✅ Required files exist
- ✅ Python imports work
- ✅ Configuration loads
- ✅ Custom modules available
- ✅ GPU/CUDA available

**Expected output:**
```
✓ PASS: Directory Structure
✓ PASS: Required Files
✓ PASS: Python Imports
✓ PASS: Configuration
✓ PASS: Custom Modules
✓ PASS: GPU Support

Total: 6/6 tests passed
✓ All tests passed! You're ready to go!
```

---

## 2️⃣ UNIT TESTS - TEST INDIVIDUAL COMPONENTS

### Test 2.1: Configuration Loading

```python
# Create test_config.py
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from config.config import DEVICE, MODEL_CONFIG, OUTPUT_DIR, DEFAULT_GENERATION_PARAMS

print("✓ Config Test 1: Device Detection")
print(f"  Device: {DEVICE}")
assert DEVICE in ["cuda", "cpu"], "Invalid device"

print("✓ Config Test 2: Model Configuration")
print(f"  Model: {MODEL_CONFIG['primary_model']}")
assert "stable-diffusion" in MODEL_CONFIG['primary_model'].lower()

print("✓ Config Test 3: Output Directory")
print(f"  Output dir: {OUTPUT_DIR}")
assert OUTPUT_DIR.exists(), "Output directory missing"

print("✓ Config Test 4: Default Parameters")
print(f"  Steps: {DEFAULT_GENERATION_PARAMS['num_inference_steps']}")
assert DEFAULT_GENERATION_PARAMS['num_inference_steps'] > 0

print("\n✅ All configuration tests passed!")
```

**Run it:**
```bash
python test_config.py
```

---

### Test 2.2: Prompt Processor

```python
# Create test_prompt_processor.py
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from src.prompt_processor import PromptProcessor

processor = PromptProcessor()

# Test 1: Safety Filtering
print("Test 1: Safety Filtering")
safe_prompt = "a beautiful sunset"
is_safe, reason = processor.is_prompt_safe(safe_prompt)
assert is_safe, f"Safe prompt rejected: {reason}"
print(f"  ✓ Safe prompt accepted: '{safe_prompt}'")

# Test 2: Unsafe Prompt Detection
unsafe_prompts = ["explicit content", "violence", "nude"]
for prompt in unsafe_prompts:
    is_safe, reason = processor.is_prompt_safe(prompt)
    assert not is_safe, f"Unsafe prompt not detected: {prompt}"
print(f"  ✓ Unsafe prompts correctly rejected")

# Test 3: Prompt Enhancement
print("\nTest 2: Prompt Enhancement")
base = "a cat"
enhanced = processor.enhance_prompt(base, style="photorealistic", quality_level="ultra")
assert len(enhanced) > len(base), "Prompt not enhanced"
print(f"  Original: '{base}'")
print(f"  Enhanced: '{enhanced[:80]}...'")
print(f"  ✓ Prompt successfully enhanced")

# Test 4: Negative Prompt Creation
print("\nTest 3: Negative Prompt Creation")
negative = processor.create_negative_prompt()
assert len(negative) > 0, "Negative prompt empty"
assert "low quality" in negative.lower(), "Missing quality descriptor"
print(f"  ✓ Negative prompt created: '{negative[:60]}...'")

# Test 5: Prompt Parsing
print("\nTest 4: Prompt Parsing")
complex_prompt = "a cat --style photorealistic --quality ultra --steps 75"
clean, args = processor.split_prompt_and_args(complex_prompt)
assert clean == "a cat", f"Clean prompt error: {clean}"
assert args['style'] == "photorealistic", f"Style parsing error: {args['style']}"
print(f"  ✓ Complex prompt parsed correctly")
print(f"    Clean prompt: '{clean}'")
print(f"    Args: {args}")

print("\n✅ All prompt processor tests passed!")
```

**Run it:**
```bash
python test_prompt_processor.py
```

---

### Test 2.3: Image Processor

```python
# Create test_image_processor.py
import sys
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))

from src.image_processor import ImageProcessor

processor = ImageProcessor()

# Test 1: Directory Creation
print("Test 1: Directory Creation")
assert processor.images_dir.exists(), "Images directory not created"
assert processor.metadata_dir.exists(), "Metadata directory not created"
print(f"  ✓ Images dir: {processor.images_dir}")
print(f"  ✓ Metadata dir: {processor.metadata_dir}")

# Test 2: Image Saving
print("\nTest 2: Image Saving")
dummy_image = Image.new("RGB", (512, 512), color="blue")
result = processor.save_image(
    image=dummy_image,
    prompt="test image",
    filename="test_image",
    format="png",
    add_watermark=False
)
assert result['success'], f"Save failed: {result}"
assert Path(result['image_path']).exists(), "Image file not created"
print(f"  ✓ Image saved: {result['filename']}")
print(f"  ✓ Path: {result['image_path']}")

# Test 3: Metadata Storage
print("\nTest 3: Metadata Storage")
metadata_file = processor.metadata_dir / "test_image.json"
assert metadata_file.exists(), "Metadata file not created"
import json
with open(metadata_file) as f:
    metadata = json.load(f)
assert metadata['prompt'] == "test image"
print(f"  ✓ Metadata stored correctly")
print(f"  ✓ Prompt: {metadata['prompt']}")

# Test 4: Gallery Metadata
print("\nTest 4: Gallery Metadata Retrieval")
gallery = processor.get_gallery_metadata()
assert isinstance(gallery, list), "Gallery not a list"
assert len(gallery) > 0, "Gallery empty"
print(f"  ✓ Found {len(gallery)} image(s) in gallery")

# Test 5: Watermarking
print("\nTest 5: Watermarking")
watermarked = processor.add_watermark(dummy_image, text="Test")
assert watermarked.size == dummy_image.size, "Watermark changed size"
print(f"  ✓ Watermark applied correctly")
print(f"  ✓ Size preserved: {watermarked.size}")

print("\n✅ All image processor tests passed!")
```

**Run it:**
```bash
python test_image_processor.py
```

---

## 3️⃣ INTEGRATION TESTS - TEST MULTIPLE COMPONENTS

### Test 3.1: End-to-End Pipeline (Without Model)

```python
# Create test_integration.py
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.prompt_processor import PromptProcessor
from src.image_processor import ImageProcessor
from PIL import Image

print("=" * 60)
print("INTEGRATION TEST: Full Pipeline")
print("=" * 60)

# Step 1: Process prompt
print("\n1️⃣ Processing Prompt")
processor = PromptProcessor()
prompt = "a sunset over mountains"
is_safe, _ = processor.is_prompt_safe(prompt)
assert is_safe, "Prompt rejected"
print(f"   ✓ Prompt validated: '{prompt}'")

enhanced = processor.enhance_prompt(prompt, style="photorealistic", quality_level="ultra")
print(f"   ✓ Prompt enhanced: '{enhanced[:60]}...'")

# Step 2: Create dummy "generated" image
print("\n2️⃣ Creating Image (simulating generation)")
image = Image.new("RGB", (512, 512), color="yellow")
print(f"   ✓ Image created: {image.size}")

# Step 3: Save with watermark
print("\n3️⃣ Processing & Saving Image")
image_processor = ImageProcessor()
result = image_processor.save_image(
    image=image,
    prompt=prompt,
    filename="integration_test",
    format="png",
    add_watermark=True,
    metadata={
        "style": "photorealistic",
        "quality": "ultra",
        "test": True
    }
)
assert result['success'], f"Save failed: {result}"
print(f"   ✓ Image saved: {result['filename']}")
print(f"   ✓ Watermark applied")

# Step 4: Verify metadata
print("\n4️⃣ Verifying Metadata")
import json
metadata_file = result['metadata_path']
with open(metadata_file) as f:
    metadata = json.load(f)
assert metadata['prompt'] == prompt
assert metadata['style'] == "photorealistic"
assert metadata['test'] == True
print(f"   ✓ Metadata verified")
print(f"   ✓ All fields correct")

# Step 5: Retrieve from gallery
print("\n5️⃣ Gallery Retrieval")
gallery = image_processor.get_gallery_metadata()
assert len(gallery) > 0, "Gallery empty"
latest = gallery[-1]
assert latest['prompt'] == prompt
print(f"   ✓ Image found in gallery")
print(f"   ✓ Gallery working correctly")

print("\n" + "=" * 60)
print("✅ INTEGRATION TEST PASSED!")
print("=" * 60)
```

**Run it:**
```bash
python test_integration.py
```

---

## 4️⃣ WEB INTERFACE TEST

### Test 4.1: Launch and Manual Test

```bash
# Start the Streamlit app
streamlit run ui/app.py
```

**Manual tests to perform:**

1. **Layout Test**
   - [ ] Page loads correctly
   - [ ] Sidebar visible
   - [ ] Three tabs visible (Generate, Gallery, Help)
   - [ ] Colors look good

2. **Load Model Test**
   - [ ] Click "Load Model" button
   - [ ] Wait for loading (first time: 5-10 min)
   - [ ] Success message appears
   - [ ] Model loads on GPU/CPU

3. **Text Input Test**
   - [ ] Enter prompt: "a cute puppy"
   - [ ] Check prompt displays
   - [ ] Text area works

4. **Parameters Test**
   - [ ] Change style: "photorealistic"
   - [ ] Change quality: "ultra"
   - [ ] Adjust sliders
   - [ ] All values update

5. **Advanced Options Test**
   - [ ] Click "Advanced Options"
   - [ ] Enter negative prompt
   - [ ] Adjust dimensions
   - [ ] All options visible

6. **Gallery Tab Test**
   - [ ] Click "Gallery" tab
   - [ ] See "No images yet" message
   - [ ] Previous images display here after generation

7. **Help Tab Test**
   - [ ] Click "Help" tab
   - [ ] Read tips
   - [ ] See prompt examples

---

## 5️⃣ CLI INTERFACE TEST

### Test 5.1: CLI Commands

```bash
# Test 1: Simple generation
python generate.py --prompt "a beautiful sunset"

# Test 2: With parameters
python generate.py --prompt "a robot" --steps 30 --guidance 8.0

# Test 3: Multiple images
python generate.py --prompt "abstract art" --num-images 2

# Test 4: Custom style
python generate.py --prompt "portrait" --style photorealistic --quality ultra

# Test 5: Custom dimensions
python generate.py --prompt "landscape" --width 512 --height 768

# Test 6: With seed (reproducible)
python generate.py --prompt "test" --seed 42

# Test 7: Different format
python generate.py --prompt "test" --format jpg

# Test 8: Custom output directory
python generate.py --prompt "test" --output ./my_images/

# Test 9: Help
python generate.py --help
```

**Expected behavior for all:**
- Command completes successfully
- Output shows: "Successfully generated X image(s)"
- Image file created in outputs/
- Metadata file created in outputs/metadata/

---

## 6️⃣ EXAMPLE USAGE TEST

### Run all examples:

```bash
python examples.py
```

**What it demonstrates:**
1. Basic generation
2. Batch generation with styles
3. Safety filtering
4. Prompt engineering
5. Gallery metadata
6. Performance info
7. Multi-format export

**Expected output:**
```
Example 1: Basic Image Generation
Generated: ./outputs/images/sunset_example.png
...
✅ All examples completed!
```

---

## 7️⃣ PERFORMANCE TESTS

### Test 7.1: Device Info

```python
# Create test_performance.py
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from src.model_manager import ModelManager
from config.config import DEVICE

manager = ModelManager(device=DEVICE)
info = manager.get_device_info()

print("Device Information:")
for key, value in info.items():
    print(f"  {key}: {value}")

# Expected output:
# Device Information:
#   device: cuda
#   using_fp16: True
#   gpu_name: NVIDIA RTX 3070
#   gpu_memory_gb: 8.0
#   available_memory_gb: 7.9
```

**Run it:**
```bash
python test_performance.py
```

---

## 8️⃣ FILE & DIRECTORY TEST

### Test 8.1: Project Structure

```bash
# Verify all directories exist
test -d config && echo "✓ config/"
test -d src && echo "✓ src/"
test -d ui && echo "✓ ui/"
test -d docs && echo "✓ docs/"

# Verify key files exist
test -f requirements.txt && echo "✓ requirements.txt"
test -f README.md && echo "✓ README.md"
test -f generate.py && echo "✓ generate.py"
test -f src/model_manager.py && echo "✓ src/model_manager.py"
test -f ui/app.py && echo "✓ ui/app.py"

# Count Python files
find . -name "*.py" -type f | wc -l
# Should show: 8+
```

---

## 9️⃣ DEPENDENCY TEST

### Test 9.1: All imports work

```python
# Create test_imports.py
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

packages = [
    ('torch', 'PyTorch'),
    ('diffusers', 'Diffusers'),
    ('transformers', 'Transformers'),
    ('PIL', 'Pillow'),
    ('streamlit', 'Streamlit'),
    ('numpy', 'NumPy'),
]

print("Testing imports...")
for module, name in packages:
    try:
        __import__(module)
        print(f"  ✓ {name}")
    except ImportError as e:
        print(f"  ✗ {name}: {e}")

# Also test our modules
try:
    from src.model_manager import ModelManager
    print(f"  ✓ ModelManager")
except ImportError as e:
    print(f"  ✗ ModelManager: {e}")

try:
    from src.prompt_processor import PromptProcessor
    print(f"  ✓ PromptProcessor")
except ImportError as e:
    print(f"  ✗ PromptProcessor: {e}")

try:
    from src.image_processor import ImageProcessor
    print(f"  ✓ ImageProcessor")
except ImportError as e:
    print(f"  ✗ ImageProcessor: {e}")
```

**Run it:**
```bash
python test_imports.py
```

---

## 🔟 COMPLETE TEST SUITE

### Run everything:

```bash
#!/bin/bash
# Create run_all_tests.sh

echo "🧪 Running all tests..."
echo ""

echo "1. Setup validation..."
python test_setup.py
echo ""

echo "2. Configuration test..."
python test_config.py
echo ""

echo "3. Prompt processor test..."
python test_prompt_processor.py
echo ""

echo "4. Image processor test..."
python test_image_processor.py
echo ""

echo "5. Integration test..."
python test_integration.py
echo ""

echo "6. Import test..."
python test_imports.py
echo ""

echo "✅ All tests completed!"
```

**Run it:**
```bash
chmod +x run_all_tests.sh
./run_all_tests.sh
```

---

## 📋 QUICK TEST CHECKLIST

```
SETUP TESTS
□ python test_setup.py              - All 6 tests pass
□ Check directories exist           - All present
□ Check files exist                 - All present

COMPONENT TESTS
□ python test_config.py             - Config loads
□ python test_prompt_processor.py   - Prompt processing works
□ python test_image_processor.py    - Image saving works
□ python test_imports.py            - All imports work

INTEGRATION TESTS
□ python test_integration.py        - End-to-end pipeline works
□ python examples.py                - All 7 examples run

WEB INTERFACE TEST
□ streamlit run ui/app.py           - App launches
□ Load model button works           - Model loads
□ Parameter controls work           - All responsive
□ Gallery tab works                 - Displays images

CLI TEST
□ python generate.py --prompt "test" - Works
□ python generate.py --help          - Help displays
□ Batch processing works             - Multiple files saved

PERFORMANCE TEST
□ Device detected correctly          - GPU or CPU
□ Memory info displayed              - Shows resources
□ Generation completes               - Within reasonable time
```

---

## ✅ EXPECTED TEST RESULTS

All tests should:
- ✅ Run without errors
- ✅ Provide clear output
- ✅ Show success messages
- ✅ Create files/directories as expected
- ✅ Handle edge cases gracefully

---

## 🐛 TROUBLESHOOTING TESTS

If a test fails:

1. **Check error message** - What specifically failed?
2. **Check TROUBLESHOOTING.md** - Is this a known issue?
3. **Verify setup** - Run `python test_setup.py` first
4. **Check imports** - Run `python test_imports.py`
5. **Check directories** - Do all folders exist?

---

**Last Updated**: November 26, 2025  
**Status**: ✅ Complete Testing Guide
