"""
Model Manager - Handles loading and caching of AI models
Supports both GPU and CPU inference with fallback options
"""

import torch
from diffusers import StableDiffusionPipeline
from diffusers import EulerDiscreteScheduler
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

class ModelManager:
    """
    Manages loading, caching, and inference of Stable Diffusion models
    """
    
    def __init__(self, model_id: str = "stabilityai/stable-diffusion-2-1", device: str = None):
        """
        Initialize ModelManager
        
        Args:
            model_id: HuggingFace model identifier
            device: 'cuda' or 'cpu'. Auto-detects if None
        """
        self.model_id = model_id
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.pipe = None
        self.use_fp16 = torch.cuda.is_available()
        
        logger.info(f"ModelManager initialized | Device: {self.device} | FP16: {self.use_fp16}")
    
    def load_model(self, cache_dir: Optional[Path] = None, 
                   enable_attention_slicing: bool = False) -> StableDiffusionPipeline:
        """
        Load Stable Diffusion model with optimizations
        
        Args:
            cache_dir: Directory to cache models
            enable_attention_slicing: For CPU/low-memory devices
            
        Returns:
            Loaded pipeline ready for inference
        """
        try:
            logger.info(f"Loading model: {self.model_id}")
            
            # Model loading configuration
            load_kwargs = {
                "torch_dtype": torch.float16 if self.use_fp16 else torch.float32,
            }
            
            if cache_dir:
                load_kwargs["cache_dir"] = str(cache_dir)
            
            # Load pipeline
            self.pipe = StableDiffusionPipeline.from_pretrained(
                self.model_id,
                **load_kwargs
            )
            
            # Scheduler optimization for quality
            self.pipe.scheduler = EulerDiscreteScheduler.from_config(
                self.pipe.scheduler.config
            )
            
            # GPU/CPU optimization
            if self.device == "cuda":
                self.pipe = self.pipe.to(self.device)
                # Enable attention slicing for lower memory usage if needed
                if enable_attention_slicing:
                    self.pipe.enable_attention_slicing()
                # Use CUDA graphs for faster inference
                try:
                    self.pipe.unet.to(memory_format=torch.channels_last)
                except:
                    pass
            else:
                self.pipe = self.pipe.to(self.device)
                self.pipe.enable_attention_slicing()
            
            logger.info(f"Model loaded successfully on {self.device}")
            return self.pipe
            
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            raise
    
    def generate_images(self, prompt: str, negative_prompt: str = "",
                       num_inference_steps: int = 50,
                       guidance_scale: float = 7.5,
                       height: int = 512,
                       width: int = 512,
                       num_images_per_prompt: int = 1,
                       seed: Optional[int] = None) -> list:
        """
        Generate images from text prompt
        
        Args:
            prompt: Text description of desired image
            negative_prompt: Things to avoid in the image
            num_inference_steps: More steps = better quality but slower
            guidance_scale: How closely to follow the prompt (higher = more adherence)
            height: Output image height
            width: Output image width
            num_images_per_prompt: Number of images to generate
            seed: Random seed for reproducibility
            
        Returns:
            List of PIL Image objects
        """
        if self.pipe is None:
            raise RuntimeError("Model not loaded. Call load_model() first.")
        
        try:
            # Set seed for reproducibility
            if seed is not None:
                generator = torch.Generator(device=self.device).manual_seed(seed)
            else:
                generator = None
            
            logger.info(f"Generating {num_images_per_prompt} image(s) from prompt: {prompt[:50]}...")
            
            # Generate images
            with torch.no_grad():
                output = self.pipe(
                    prompt=prompt,
                    negative_prompt=negative_prompt,
                    num_inference_steps=num_inference_steps,
                    guidance_scale=guidance_scale,
                    height=height,
                    width=width,
                    num_images_per_prompt=num_images_per_prompt,
                    generator=generator,
                )
            
            images = output.images
            logger.info(f"Successfully generated {len(images)} image(s)")
            return images
            
        except Exception as e:
            logger.error(f"Error generating images: {e}")
            raise
    
    def clear_cache(self):
        """Clear model from memory"""
        if self.pipe is not None:
            del self.pipe
            self.pipe = None
            if self.device == "cuda":
                torch.cuda.empty_cache()
            logger.info("Model cache cleared")
    
    def get_device_info(self) -> dict:
        """Get information about current device"""
        info = {
            "device": self.device,
            "using_fp16": self.use_fp16,
        }
        
        if self.device == "cuda":
            info["gpu_name"] = torch.cuda.get_device_name(0)
            info["gpu_memory_gb"] = torch.cuda.get_device_properties(0).total_memory / 1e9
            info["available_memory_gb"] = torch.cuda.mem_get_info()[0] / 1e9
        
        return info


# Example usage
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Initialize manager
    manager = ModelManager(model_id="stabilityai/stable-diffusion-2-1")
    
    # Load model
    pipe = manager.load_model()
    
    # Generate image
    prompt = "A serene landscape with mountains and a sunset, highly detailed, 4K"
    images = manager.generate_images(
        prompt=prompt,
        num_inference_steps=50,
        guidance_scale=7.5
    )
    
    # Save first image
    images[0].save("output.png")
    print("Image saved as output.png")
