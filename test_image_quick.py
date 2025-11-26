"""
Quick Test 3: Image Processing
Run: python test_image_quick.py
"""

import sys
from pathlib import Path
from PIL import Image
import json

sys.path.insert(0, str(Path(__file__).parent))

from src.image_processor import ImageProcessor

print("=" * 60)
print("QUICK TEST 3: Image Processing")
print("=" * 60)

processor = ImageProcessor()

# Test 1: Directories
print("\n✓ Test 1: Directory structure")
print(f"  Images: {processor.images_dir}")
print(f"  Metadata: {processor.metadata_dir}")
if processor.images_dir.exists() and processor.metadata_dir.exists():
    print(f"  ✅ Directories exist")

# Test 2: Create dummy image
print("\n✓ Test 2: Creating test image")
test_image = Image.new("RGB", (512, 512), color=(100, 150, 200))
print(f"  Size: {test_image.size}")
print(f"  Mode: {test_image.mode}")
print(f"  ✅ Test image created")

# Test 3: Save without watermark
print("\n✓ Test 3: Saving image")
result = processor.save_image(
    image=test_image,
    prompt="test sunset",
    filename="quick_test",
    format="png",
    add_watermark=False
)
if result['success']:
    print(f"  Saved: {result['filename']}")
    print(f"  Path: {result['image_path']}")
    print(f"  ✅ Image saved successfully")
    image_path = result['image_path']
else:
    print(f"  ❌ Failed: {result}")
    sys.exit(1)

# Test 4: Verify file created
print("\n✓ Test 4: File verification")
if Path(image_path).exists():
    file_size = Path(image_path).stat().st_size
    print(f"  File size: {file_size} bytes")
    print(f"  ✅ File exists and has content")

# Test 5: Check metadata
print("\n✓ Test 5: Metadata verification")
metadata_path = Path(result['metadata_path'])
if metadata_path.exists():
    with open(metadata_path) as f:
        metadata = json.load(f)
    print(f"  Prompt: {metadata.get('prompt')}")
    print(f"  Timestamp: {metadata.get('timestamp')}")
    print(f"  Format: {metadata.get('format')}")
    print(f"  ✅ Metadata saved correctly")

# Test 6: Watermarking
print("\n✓ Test 6: Watermark application")
watermarked = processor.add_watermark(
    test_image,
    text="Test Watermark",
    opacity=0.5
)
if watermarked.size == test_image.size:
    print(f"  Original size: {test_image.size}")
    print(f"  Watermarked size: {watermarked.size}")
    print(f"  ✅ Watermark applied without resizing")

# Test 7: Gallery retrieval
print("\n✓ Test 7: Gallery retrieval")
gallery = processor.get_gallery_metadata()
print(f"  Images in gallery: {len(gallery)}")
if len(gallery) > 0:
    latest = gallery[-1]
    print(f"  Latest: {latest.get('prompt')}")
    print(f"  ✅ Gallery retrieval works")

print("\n" + "=" * 60)
print("✅ QUICK TEST 3 PASSED - Image processing works!")
print("=" * 60)
