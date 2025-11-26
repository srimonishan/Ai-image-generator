"""
Utility functions for common operations
"""

import logging
from pathlib import Path
import torch
from typing import Dict, Tuple

logger = logging.getLogger(__name__)

def get_device_info() -> Dict:
    """
    Get detailed information about the device
    
    Returns:
        Dictionary with device information
    """
    
    info = {
        "device": "cuda" if torch.cuda.is_available() else "cpu",
        "pytorch_version": torch.__version__,
    }
    
    if info["device"] == "cuda":
        info["gpu_name"] = torch.cuda.get_device_name(0)
        info["gpu_memory_gb"] = torch.cuda.get_device_properties(0).total_memory / 1e9
        info["available_memory_gb"] = torch.cuda.mem_get_info()[0] / 1e9
        info["cuda_version"] = torch.version.cuda
    
    return info

def estimate_generation_time(num_steps: int, num_images: int, device: str = "cuda") -> float:
    """
    Estimate generation time based on parameters
    (These are rough estimates)
    
    Args:
        num_steps: Number of inference steps
        num_images: Number of images to generate
        device: 'cuda' or 'cpu'
        
    Returns:
        Estimated time in seconds
    """
    
    # Time per step per image (rough estimates in seconds)
    if device == "cuda":
        time_per_step = 0.05  # ~50ms per step on modern GPU
    else:
        time_per_step = 0.5   # ~500ms per step on CPU
    
    total_time = num_steps * num_images * time_per_step
    return total_time

def format_file_size(bytes: int) -> str:
    """
    Format bytes to human-readable size
    
    Args:
        bytes: Size in bytes
        
    Returns:
        Formatted size string
    """
    
    for unit in ["B", "KB", "MB", "GB"]:
        if bytes < 1024:
            return f"{bytes:.2f} {unit}"
        bytes /= 1024
    
    return f"{bytes:.2f} TB"

def validate_image_dimensions(width: int, height: int) -> Tuple[bool, str]:
    """
    Validate image dimensions
    
    Args:
        width: Image width
        height: Image height
        
    Returns:
        (is_valid: bool, message: str)
    """
    
    if width < 256 or width > 1024:
        return False, "Width must be between 256 and 1024"
    
    if height < 256 or height > 1024:
        return False, "Height must be between 256 and 1024"
    
    # Check if divisible by 64 (requirement for diffusion models)
    if width % 64 != 0 or height % 64 != 0:
        return False, "Width and height must be divisible by 64"
    
    return True, "Dimensions are valid"

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    print("Device Info:")
    print(get_device_info())
    
    print("\nEstimated Generation Times:")
    print(f"50 steps, 1 image on GPU: {estimate_generation_time(50, 1, 'cuda'):.2f}s")
    print(f"50 steps, 1 image on CPU: {estimate_generation_time(50, 1, 'cpu'):.2f}s")
