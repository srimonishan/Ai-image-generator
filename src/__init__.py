"""
AI Image Generator Package
"""

__version__ = "1.0.0"
__author__ = "Your Name"
__email__ = "your.email@example.com"

from src.model_manager import ModelManager
from src.prompt_processor import PromptProcessor
from src.image_processor import ImageProcessor

__all__ = [
    "ModelManager",
    "PromptProcessor",
    "ImageProcessor",
]
