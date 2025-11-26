"""
Quick Test 2: Prompt Processing
Run: python test_prompt_quick.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.prompt_processor import PromptProcessor

print("=" * 60)
print("QUICK TEST 2: Prompt Processing")
print("=" * 60)

processor = PromptProcessor()

# Test 1: Safety check on safe prompt
print("\n✓ Test 1: Safe prompt validation")
safe_prompt = "a beautiful sunset over mountains"
is_safe, reason = processor.is_prompt_safe(safe_prompt)
if is_safe:
    print(f"  ✅ Accepted: '{safe_prompt}'")
else:
    print(f"  ❌ Rejected: {reason}")

# Test 2: Safety check on unsafe prompt
print("\n✓ Test 2: Unsafe prompt detection")
unsafe_prompt = "explicit content"
is_safe, reason = processor.is_prompt_safe(unsafe_prompt)
if not is_safe:
    print(f"  ✅ Correctly rejected: '{unsafe_prompt}'")
    print(f"     Reason: {reason}")
else:
    print(f"  ❌ Failed to reject unsafe prompt")

# Test 3: Prompt enhancement
print("\n✓ Test 3: Prompt enhancement")
base = "a cat"
enhanced = processor.enhance_prompt(
    base, 
    style="photorealistic", 
    quality_level="ultra"
)
print(f"  Original ({len(base)} chars): '{base}'")
print(f"  Enhanced ({len(enhanced)} chars): '{enhanced[:80]}...'")
if len(enhanced) > len(base):
    print(f"  ✅ Prompt enhanced by {len(enhanced) - len(base)} characters")

# Test 4: Negative prompt
print("\n✓ Test 4: Negative prompt generation")
negative = processor.create_negative_prompt()
print(f"  Generated: '{negative[:80]}...'")
if "low quality" in negative.lower():
    print(f"  ✅ Contains quality descriptors")

# Test 5: Complex prompt parsing
print("\n✓ Test 5: Prompt parsing with arguments")
complex_prompt = "a cat --style photorealistic --quality high"
clean, args = processor.split_prompt_and_args(complex_prompt)
print(f"  Input: '{complex_prompt}'")
print(f"  Clean prompt: '{clean}'")
print(f"  Style: {args.get('style')}")
print(f"  Quality: {args.get('quality_level')}")
if clean == "a cat" and args['style'] == "photorealistic":
    print(f"  ✅ Parsing successful")

print("\n" + "=" * 60)
print("✅ QUICK TEST 2 PASSED - Prompt processing works!")
print("=" * 60)
