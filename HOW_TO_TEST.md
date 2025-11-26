# 🚀 HOW TO TEST - Complete Workflow

## Step-by-Step Testing Guide

### ⚠️ PREREQUISITES

Before testing, you MUST install dependencies:

```bash
cd /run/media/monishan/hdd/Ml\ intern

# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # Linux/Mac
# Or on Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

This takes 2-5 minutes depending on internet speed.

---

## 🧪 TEST PHASES

### PHASE 1: Installation Verification (2 minutes)

After installing requirements, run:

```bash
# Activate venv first (if not already activated)
source venv/bin/activate

# Run setup test
python test_setup.py
```

**Expected output:**
```
✓ PASS: Directory Structure
✓ PASS: Required Files  
✓ PASS: Python Imports
✓ PASS: Configuration
✓ PASS: Custom Modules
✓ PASS: GPU Support

Total: 6/6 tests passed
✅ All tests passed! You're ready to go!
```

---

### PHASE 2: Quick Component Tests (5 minutes)

Test each component individually:

#### Test 2.1: Configuration & Imports
```bash
source venv/bin/activate
python test_config_imports.py
```

**Expected:**
```
✓ Test 1: Loading configuration...
  Device: cpu (or cuda)
  Model: stabilityai/stable-diffusion-2-1
  Output: /path/to/outputs
  ✅ Configuration loaded successfully!

✓ Test 2: Importing custom modules...
  ✓ PromptProcessor
  ✓ ImageProcessor
  ✓ ModelManager
  ✅ All modules imported successfully!

✓ Test 3: Checking dependencies...
  ✓ PyTorch
  ✓ Pillow
  ✓ NumPy
  ✅ All dependencies present!

✅ QUICK TEST 1 PASSED
```

#### Test 2.2: Prompt Processing
```bash
source venv/bin/activate
python test_prompt_quick.py
```

**Expected:**
```
✓ Test 1: Safe prompt validation
  ✅ Accepted: 'a beautiful sunset over mountains'

✓ Test 2: Unsafe prompt detection
  ✅ Correctly rejected: 'explicit content'
     Reason: Prompt contains inappropriate keyword: explicit

✓ Test 3: Prompt enhancement
  Original (5 chars): 'a cat'
  Enhanced (150+ chars): 'a cat, digital art, oil painting, ...
  ✅ Prompt enhanced by 145+ characters

✓ Test 4: Negative prompt generation
  Generated: '(worst quality, low quality, normal quality:1.5), blurry, pixelated, ugly...'
  ✅ Contains quality descriptors

✓ Test 5: Prompt parsing with arguments
  Input: 'a cat --style photorealistic --quality high'
  Clean prompt: 'a cat'
  Style: photorealistic
  Quality: high
  ✅ Parsing successful

✅ QUICK TEST 2 PASSED
```

#### Test 2.3: Image Processing
```bash
source venv/bin/activate
python test_image_quick.py
```

**Expected:**
```
✓ Test 1: Directory structure
  Images: /path/to/outputs/images
  Metadata: /path/to/outputs/metadata
  ✅ Directories exist

✓ Test 2: Creating test image
  Size: (512, 512)
  Mode: RGB
  ✅ Test image created

✓ Test 3: Saving image
  Saved: quick_test.png
  Path: /path/to/outputs/images/quick_test.png
  ✅ Image saved successfully

✓ Test 4: File verification
  File size: 12345 bytes
  ✅ File exists and has content

✓ Test 5: Metadata verification
  Prompt: test sunset
  Timestamp: 2025-11-26T18:30:00.000000
  Format: png
  ✅ Metadata saved correctly

✓ Test 6: Watermark application
  Original size: (512, 512)
  Watermarked size: (512, 512)
  ✅ Watermark applied without resizing

✓ Test 7: Gallery retrieval
  Images in gallery: 1
  Latest: test sunset
  ✅ Gallery retrieval works

✅ QUICK TEST 3 PASSED
```

---

### PHASE 3: Full Examples (5 minutes)

Run all usage examples:

```bash
source venv/bin/activate
python examples.py
```

**What happens:**
- Demonstrates 7 different use cases
- Shows output for each
- Takes ~5 minutes total

---

### PHASE 4: Web Interface Test (Interactive)

Start the web app:

```bash
source venv/bin/activate
streamlit run ui/app.py
```

**What to check:**
1. ✅ Browser opens to http://localhost:8501
2. ✅ Page displays without errors
3. ✅ Sidebar visible with "Load Model" button
4. ✅ Three tabs visible: Generate, Gallery, Help
5. ✅ Text input field works
6. ✅ Parameter sliders appear
7. ✅ Help section displays examples

**Note**: Don't click "Load Model" yet (it takes 5-10 min first time and requires GPU/CPU resources)

---

### PHASE 5: CLI Interface Test (Optional)

Test command-line tool:

```bash
source venv/bin/activate

# Test 1: Help
python generate.py --help

# Test 2: Basic prompt (without actual generation)
python generate.py --prompt "a test" 2>&1 | head -20
```

---

## 📋 QUICK TEST CHECKLIST

### Pre-Flight
- [ ] Python 3.8+ installed: `python --version`
- [ ] Virtual environment created
- [ ] Dependencies installed: `pip list | grep torch`
- [ ] In project directory

### Core Tests (Run these in order)
- [ ] `python test_setup.py` → 6/6 tests pass
- [ ] `python test_config_imports.py` → All sections ✅
- [ ] `python test_prompt_quick.py` → All tests pass
- [ ] `python test_image_quick.py` → All tests pass

### Integration
- [ ] `python examples.py` → Completes without errors
- [ ] `streamlit run ui/app.py` → Loads and displays

### Final Status
- [ ] All quick tests passed
- [ ] Examples ran successfully
- [ ] Web interface loads
- [ ] Ready for actual image generation

---

## 🎯 COMPLETE TEST COMMAND SEQUENCE

Copy and paste this to run all tests at once:

```bash
#!/bin/bash
# Save as: run_tests.sh

echo "🧪 AI IMAGE GENERATOR - COMPLETE TEST SUITE"
echo ""

# Activate venv
source venv/bin/activate

echo "PHASE 1: Setup Validation"
echo "========================"
python test_setup.py
if [ $? -ne 0 ]; then echo "❌ Setup test failed!"; exit 1; fi
echo ""

echo "PHASE 2: Component Tests"
echo "======================="
echo "Test 1: Config & Imports"
python test_config_imports.py
if [ $? -ne 0 ]; then echo "❌ Config test failed!"; exit 1; fi
echo ""

echo "Test 2: Prompt Processing"
python test_prompt_quick.py
if [ $? -ne 0 ]; then echo "❌ Prompt test failed!"; exit 1; fi
echo ""

echo "Test 3: Image Processing"
python test_image_quick.py
if [ $? -ne 0 ]; then echo "❌ Image test failed!"; exit 1; fi
echo ""

echo "PHASE 3: Examples"
echo "================="
python examples.py
if [ $? -ne 0 ]; then echo "❌ Examples failed!"; exit 1; fi
echo ""

echo "✅ ALL TESTS PASSED!"
echo ""
echo "Next: streamlit run ui/app.py"
```

Run it:
```bash
chmod +x run_tests.sh
./run_tests.sh
```

---

## 🐛 COMMON TEST ISSUES & FIXES

### Issue 1: "ModuleNotFoundError: No module named 'torch'"
**Solution:**
```bash
pip install -r requirements.txt
```

### Issue 2: "test_setup.py: command not found"
**Solution:**
```bash
python test_setup.py  # Use python, not just script name
```

### Issue 3: "Permission denied"
**Solution:**
```bash
chmod +x test_setup.py
```

### Issue 4: "CUDA not available" (GPU test)
**This is OK!** CPU fallback works fine. The test will show:
```
✓ CUDA not available (will use CPU)
```

### Issue 5: "Port 8501 already in use"
**Solution:**
```bash
streamlit run ui/app.py --server.port 8502
```

---

## ✅ TEST RESULTS INTERPRETATION

### All Tests Passing ✅
```
✓ Setup test: 6/6 ✓
✓ Config test: All ✓
✓ Prompt test: All ✓
✓ Image test: All ✓
✓ Examples: All ✓
```
**Status**: Ready to deploy!

### Some Tests Failing ❌
Check:
1. Are you in the virtual environment?
2. Did you install requirements?
3. Are all directories present?
4. Check error message for specifics

### GPU Test Shows "Not Available" ⚠️
**This is fine!** The system will use CPU instead.
- CPU will be slower (5-15 min per image)
- GPU will be faster (1-3 min per image)
- Both work correctly

---

## 🎬 TEST EXECUTION TIME

| Test | Time | Notes |
|------|------|-------|
| test_setup.py | 30 sec | Quick validation |
| test_config_imports.py | 5 sec | Imports check |
| test_prompt_quick.py | 10 sec | Processing test |
| test_image_quick.py | 10 sec | Creates test file |
| examples.py | 5 min | Shows use cases |
| streamlit launch | 5 sec | Interface loads |
| **Total** | **~6 min** | Without actual generation |

---

## 🚀 WHAT'S NEXT AFTER TESTS PASS?

### Option 1: Generate Your First Image (Web UI)
```bash
source venv/bin/activate
streamlit run ui/app.py
# Click "Load Model" (first time: 5-10 min)
# Enter: "a beautiful sunset"
# Click "Generate"
# Wait 1-3 minutes
# Download image!
```

### Option 2: Use CLI
```bash
source venv/bin/activate
python generate.py --prompt "a cute robot" --steps 30
```

### Option 3: Push to GitHub
```bash
cd /run/media/monishan/hdd/Ml\ intern
git init
git add .
git commit -m "AI Image Generator - Complete"
git remote add origin https://github.com/USERNAME/ai-image-generator.git
git push -u origin main
```

---

## 📞 TESTING SUPPORT

**If tests fail**, check:
1. **QUICKSTART.md** - Installation troubleshooting
2. **docs/TROUBLESHOOTING.md** - Common issues
3. **Error message** - What specifically failed?

---

**Remember:**
- Tests validate functionality ✅
- Tests don't use the GPU heavily
- Actual image generation is tested separately
- All tests should pass before deployment

**Status**: Ready to test! 🚀
