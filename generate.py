"""
Main entry point for CLI-based image generation
Alternative to Streamlit for batch processing or scripting
"""

import argparse
import logging
import sys
from pathlib import Path
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.model_manager import ModelManager
from src.prompt_processor import PromptProcessor
from src.image_processor import ImageProcessor
from config.config import MODEL_CONFIG, DEVICE, OUTPUT_DIR, MODELS_DIR

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    """Main CLI interface"""
    
    parser = argparse.ArgumentParser(
        description="AI Image Generator - Convert text prompts to images",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python generate.py --prompt "a sunset over mountains"
  python generate.py --prompt "cute robot" --num-images 2 --steps 50
  python generate.py --prompt "abstract art" --style artistic --quality ultra
        """
    )
    
    # Required arguments
    parser.add_argument(
        "--prompt",
        type=str,
        required=True,
        help="Text prompt for image generation"
    )
    
    # Optional arguments
    parser.add_argument(
        "--num-images",
        type=int,
        default=1,
        help="Number of images to generate (1-4)"
    )
    
    parser.add_argument(
        "--steps",
        type=int,
        default=50,
        help="Inference steps (20-100). More steps = better quality but slower"
    )
    
    parser.add_argument(
        "--guidance",
        type=float,
        default=7.5,
        help="Guidance scale (1-20). Higher = more adherence to prompt"
    )
    
    parser.add_argument(
        "--style",
        type=str,
        choices=["photorealistic", "artistic", "cartoon", "scifi", "fantasy", "anime"],
        help="Visual style for the image"
    )
    
    parser.add_argument(
        "--quality",
        type=str,
        default="high",
        choices=["low", "medium", "high", "ultra"],
        help="Output quality level"
    )
    
    parser.add_argument(
        "--negative-prompt",
        type=str,
        default="",
        help="Things to avoid in the image"
    )
    
    parser.add_argument(
        "--width",
        type=int,
        default=512,
        help="Image width (256-768, must be divisible by 64)"
    )
    
    parser.add_argument(
        "--height",
        type=int,
        default=512,
        help="Image height (256-768, must be divisible by 64)"
    )
    
    parser.add_argument(
        "--seed",
        type=int,
        default=0,
        help="Random seed for reproducibility (0 = random)"
    )
    
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Output directory (default: ./outputs)"
    )
    
    parser.add_argument(
        "--format",
        type=str,
        default="png",
        choices=["png", "jpg"],
        help="Output image format"
    )
    
    parser.add_argument(
        "--no-watermark",
        action="store_true",
        help="Don't add watermark to images"
    )
    
    args = parser.parse_args()
    
    # Validate arguments
    if args.num_images < 1 or args.num_images > 4:
        logger.error("Number of images must be 1-4")
        return
    
    if args.width % 64 != 0 or args.height % 64 != 0:
        logger.error("Width and height must be divisible by 64")
        return
    
    # Setup
    output_dir = Path(args.output) if args.output else OUTPUT_DIR
    logger.info(f"Using device: {DEVICE}")
    logger.info(f"Output directory: {output_dir}")
    
    try:
        # Initialize components
        logger.info("Initializing model manager...")
        model_manager = ModelManager(
            model_id=MODEL_CONFIG["primary_model"],
            device=DEVICE
        )
        
        logger.info("Loading model... (this may take a few minutes)")
        model_manager.load_model(
            cache_dir=MODELS_DIR,
            enable_attention_slicing=(DEVICE == "cpu")
        )
        
        logger.info("Initializing processors...")
        prompt_processor = PromptProcessor()
        image_processor = ImageProcessor(output_dir=output_dir)
        
        # Check prompt safety
        is_safe, reason = prompt_processor.is_prompt_safe(args.prompt)
        if not is_safe:
            logger.error(f"Prompt rejected: {reason}")
            return
        
        # Enhance prompt
        enhanced_prompt = prompt_processor.enhance_prompt(
            args.prompt,
            style=args.style,
            quality_level=args.quality
        )
        logger.info(f"Original: {args.prompt}")
        logger.info(f"Enhanced: {enhanced_prompt}")
        
        # Create negative prompt
        negative_prompt = prompt_processor.create_negative_prompt(args.negative_prompt)
        
        # Generate images
        logger.info(f"Generating {args.num_images} image(s) with {args.steps} steps...")
        images = model_manager.generate_images(
            prompt=enhanced_prompt,
            negative_prompt=negative_prompt,
            num_inference_steps=args.steps,
            guidance_scale=args.guidance,
            height=args.height,
            width=args.width,
            num_images_per_prompt=args.num_images,
            seed=args.seed if args.seed > 0 else None,
        )
        
        # Save images
        logger.info("Saving images...")
        batch_name = datetime.now().strftime("%Y%m%d_%H%M%S")
        save_results = image_processor.save_batch(
            images=images,
            prompt=args.prompt,
            batch_name=batch_name,
            format=args.format,
            add_watermark=not args.no_watermark,
            metadata={
                "style": args.style,
                "quality": args.quality,
                "steps": args.steps,
                "guidance_scale": args.guidance,
            }
        )
        
        # Report results
        logger.info(f"\n{'='*60}")
        logger.info(f"✅ Successfully generated {len(images)} image(s)")
        logger.info(f"{'='*60}")
        for idx, result in enumerate(save_results, 1):
            if result["success"]:
                logger.info(f"Image {idx}: {result['image_path']}")
        
    except Exception as e:
        logger.error(f"❌ Error: {e}", exc_info=True)
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
