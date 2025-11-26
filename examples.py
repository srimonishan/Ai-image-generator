"""
Example usage of AI Image Generator as a Python library
This shows how to use the system programmatically
"""

import sys
from pathlib import Path
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.model_manager import ModelManager
from src.prompt_processor import PromptProcessor
from src.image_processor import ImageProcessor
from config.config import MODEL_CONFIG, DEVICE, OUTPUT_DIR, MODELS_DIR


def example_basic_generation():
    """Basic image generation"""
    logger.info("=" * 60)
    logger.info("Example 1: Basic Image Generation")
    logger.info("=" * 60)
    
    # Initialize components
    model_manager = ModelManager(model_id=MODEL_CONFIG["primary_model"], device=DEVICE)
    model_manager.load_model(cache_dir=MODELS_DIR)
    
    prompt_processor = PromptProcessor()
    image_processor = ImageProcessor(output_dir=OUTPUT_DIR)
    
    # Generate image
    prompt = "a beautiful sunset over mountains"
    enhanced_prompt = prompt_processor.enhance_prompt(prompt, quality_level="high")
    
    images = model_manager.generate_images(
        prompt=enhanced_prompt,
        num_inference_steps=50,
        guidance_scale=7.5,
    )
    
    # Save
    result = image_processor.save_image(
        image=images[0],
        prompt=prompt,
        filename="sunset_example",
        format="png"
    )
    
    logger.info(f"Generated: {result['image_path']}")
    model_manager.clear_cache()


def example_batch_generation():
    """Generate multiple images with different styles"""
    logger.info("\n" + "=" * 60)
    logger.info("Example 2: Batch Generation with Different Styles")
    logger.info("=" * 60)
    
    model_manager = ModelManager(model_id=MODEL_CONFIG["primary_model"], device=DEVICE)
    model_manager.load_model(cache_dir=MODELS_DIR)
    
    prompt_processor = PromptProcessor()
    image_processor = ImageProcessor(output_dir=OUTPUT_DIR)
    
    # Define style variations
    styles = {
        "photorealistic": {
            "prompt": "a portrait of a woman",
            "style": "photorealistic",
            "quality_level": "ultra"
        },
        "artistic": {
            "prompt": "a portrait of a woman",
            "style": "artistic",
            "quality_level": "high"
        },
        "anime": {
            "prompt": "a portrait of a woman",
            "style": "anime",
            "quality_level": "high"
        },
    }
    
    for style_name, params in styles.items():
        try:
            prompt = params["prompt"]
            style = params["style"]
            quality = params["quality_level"]
            
            # Enhance prompt
            enhanced = prompt_processor.enhance_prompt(
                prompt,
                style=style,
                quality_level=quality
            )
            
            # Generate
            images = model_manager.generate_images(
                prompt=enhanced,
                num_inference_steps=50,
                guidance_scale=7.5,
                num_images_per_prompt=1,
            )
            
            # Save
            result = image_processor.save_image(
                image=images[0],
                prompt=prompt,
                filename=f"portrait_{style_name}",
                format="png",
                metadata={"style": style, "quality": quality}
            )
            
            logger.info(f"Generated {style_name}: {result['filename']}")
        except Exception as e:
            logger.error(f"Error generating {style_name}: {e}")
    
    model_manager.clear_cache()


def example_safety_filtering():
    """Demonstrate safety filtering"""
    logger.info("\n" + "=" * 60)
    logger.info("Example 3: Safety Filtering")
    logger.info("=" * 60)
    
    prompt_processor = PromptProcessor()
    
    # Safe prompts
    safe_prompts = [
        "a cute puppy playing in a park",
        "a beautiful landscape with mountains",
        "abstract geometric art",
    ]
    
    # Potentially problematic prompts
    unsafe_prompts = [
        "explicit content",
        "violent scene",
        "hateful image",
    ]
    
    logger.info("Testing safe prompts:")
    for prompt in safe_prompts:
        is_safe, reason = prompt_processor.is_prompt_safe(prompt)
        logger.info(f"  '{prompt[:40]}...' → Safe: {is_safe}")
    
    logger.info("\nTesting potentially unsafe prompts:")
    for prompt in unsafe_prompts:
        is_safe, reason = prompt_processor.is_prompt_safe(prompt)
        logger.info(f"  '{prompt}' → Safe: {is_safe}, Reason: {reason}")


def example_prompt_engineering():
    """Demonstrate prompt enhancement"""
    logger.info("\n" + "=" * 60)
    logger.info("Example 4: Prompt Engineering")
    logger.info("=" * 60)
    
    prompt_processor = PromptProcessor()
    
    base_prompt = "a cat"
    
    # Different quality levels
    qualities = ["low", "medium", "high", "ultra"]
    
    logger.info(f"Original prompt: '{base_prompt}'\n")
    
    for quality in qualities:
        enhanced = prompt_processor.enhance_prompt(
            base_prompt,
            style="photorealistic",
            quality_level=quality
        )
        logger.info(f"Quality '{quality}':")
        logger.info(f"  {enhanced}\n")


def example_gallery_metadata():
    """Display previously generated images"""
    logger.info("\n" + "=" * 60)
    logger.info("Example 5: Gallery Metadata Retrieval")
    logger.info("=" * 60)
    
    image_processor = ImageProcessor(output_dir=OUTPUT_DIR)
    gallery = image_processor.get_gallery_metadata()
    
    logger.info(f"Found {len(gallery)} generated image(s):\n")
    
    for idx, metadata in enumerate(gallery[-5:]):  # Show last 5
        logger.info(f"Image {idx + 1}:")
        logger.info(f"  Prompt: {metadata.get('prompt', 'N/A')}")
        logger.info(f"  Timestamp: {metadata.get('timestamp', 'N/A')}")
        logger.info(f"  Size: {metadata.get('image_size', 'N/A')}")
        logger.info(f"  Format: {metadata.get('format', 'N/A')}\n")


def example_performance_info():
    """Show device and performance information"""
    logger.info("\n" + "=" * 60)
    logger.info("Example 6: Device & Performance Information")
    logger.info("=" * 60)
    
    model_manager = ModelManager(device=DEVICE)
    device_info = model_manager.get_device_info()
    
    logger.info("Device Information:")
    for key, value in device_info.items():
        if isinstance(value, float):
            logger.info(f"  {key}: {value:.2f}")
        else:
            logger.info(f"  {key}: {value}")
    
    # Estimate times
    from src.utils import estimate_generation_time
    
    logger.info("\nEstimated Generation Times:")
    for steps in [30, 50, 75]:
        estimated = estimate_generation_time(steps, num_images=1, device=DEVICE)
        logger.info(f"  {steps} steps: ~{estimated:.1f} seconds")


def example_multiple_exports():
    """Save image in multiple formats"""
    logger.info("\n" + "=" * 60)
    logger.info("Example 7: Multi-Format Export")
    logger.info("=" * 60)
    
    model_manager = ModelManager(model_id=MODEL_CONFIG["primary_model"], device=DEVICE)
    model_manager.load_model(cache_dir=MODELS_DIR)
    
    prompt_processor = PromptProcessor()
    image_processor = ImageProcessor(output_dir=OUTPUT_DIR)
    
    prompt = "abstract art"
    enhanced = prompt_processor.enhance_prompt(prompt, style="abstract", quality_level="high")
    
    images = model_manager.generate_images(prompt=enhanced, num_images_per_prompt=1)
    
    # Export to multiple formats
    formats = ["png", "jpg"]
    results = image_processor.export_to_formats(
        image=images[0],
        prompt=prompt,
        base_filename="abstract_export",
        formats=formats
    )
    
    logger.info(f"Exported {len(results)} format(s):")
    for result in results:
        if result['success']:
            logger.info(f"  {result['image_path']}")
    
    model_manager.clear_cache()


def main():
    """Run all examples"""
    
    examples = [
        ("Basic Generation", example_basic_generation),
        ("Batch Generation", example_batch_generation),
        ("Safety Filtering", example_safety_filtering),
        ("Prompt Engineering", example_prompt_engineering),
        ("Gallery Metadata", example_gallery_metadata),
        ("Performance Info", example_performance_info),
        ("Multi-Format Export", example_multiple_exports),
    ]
    
    for example_name, example_func in examples:
        try:
            example_func()
        except Exception as e:
            logger.error(f"Error in {example_name}: {e}", exc_info=True)
    
    logger.info("\n" + "=" * 60)
    logger.info("All examples completed!")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
