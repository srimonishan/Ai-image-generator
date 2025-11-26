"""
Prompt Processor - Handles prompt engineering and enhancement
"""

import logging
from typing import Tuple
from better_profanity import profanity

logger = logging.getLogger(__name__)

class PromptProcessor:
    """
    Processes and enhances text prompts for better image generation
    """
    
    def __init__(self):
        """Initialize prompt processor with safety checks"""
        # Add common inappropriate terms
        self.inappropriate_keywords = [
            "nude", "nsfw", "explicit", "violence", "gore", "hate", "racist",
            "illegal", "drug", "weapon", "kill", "murder", "suicide", "rape"
        ]
        profanity.load_censor_words()
    
    def is_prompt_safe(self, prompt: str) -> Tuple[bool, str]:
        """
        Check if prompt is appropriate for generation
        
        Args:
            prompt: Text prompt to check
            
        Returns:
            (is_safe: bool, reason: str)
        """
        prompt_lower = prompt.lower()
        
        # Check for inappropriate keywords
        for keyword in self.inappropriate_keywords:
            if keyword in prompt_lower:
                return False, f"Prompt contains inappropriate keyword: {keyword}"
        
        # Check for profanity
        if profanity.contains_profanity(prompt):
            censored = profanity.censor(prompt)
            return False, f"Prompt contains profanity: {censored}"
        
        return True, "Prompt is safe"
    
    def enhance_prompt(self, base_prompt: str, style: str = None,
                      quality_level: str = "high") -> str:
        """
        Enhance prompt with quality descriptors
        
        Args:
            base_prompt: Original user prompt
            style: Style template (photorealistic, artistic, etc.)
            quality_level: 'low', 'medium', 'high', 'ultra'
            
        Returns:
            Enhanced prompt string
        """
        
        style_descriptors = {
            "photorealistic": "professional photograph, highly detailed, 4K, sharp focus, "
                            "cinematic, studio lighting, best quality",
            "artistic": "digital art, oil painting, watercolor, highly detailed, "
                       "masterpiece, best quality, artistic",
            "cartoon": "cartoon style, vibrant colors, illustration, comic art, "
                      "fun, playful, colorful",
            "scifi": "science fiction, futuristic, cyberpunk, neon lights, "
                    "dystopian, advanced technology",
            "fantasy": "fantasy art, magical, epic, mythical, mystical, "
                      "intricate details, majestic",
            "abstract": "abstract art, modern, contemporary, geometric, "
                       "colorful, experimental",
            "anime": "anime style, manga, Japanese art, expressive eyes, "
                    "vibrant colors, detailed backgrounds",
            "vintage": "vintage, retro, 70s, 80s, nostalgic, film grain, "
                      "warm tones",
            "minimalist": "minimalist, simple, clean, minimalism, monochromatic, "
                         "elegant, modern",
        }
        
        quality_descriptors = {
            "low": "simple, basic",
            "medium": "detailed, well-executed",
            "high": "highly detailed, professional, 4K, best quality",
            "ultra": "ultra detailed, masterpiece, 4K, 8K, professional, "
                    "highly intricate, perfect quality",
        }
        
        # Build enhanced prompt
        enhanced = base_prompt
        
        # Add style
        if style and style in style_descriptors:
            enhanced += f", {style_descriptors[style]}"
        
        # Add quality
        if quality_level in quality_descriptors:
            enhanced += f", {quality_descriptors[quality_level]}"
        
        logger.info(f"Enhanced prompt: {enhanced[:100]}...")
        return enhanced
    
    def create_negative_prompt(self, base_negative: str = "",
                             avoid_quality: bool = True) -> str:
        """
        Create or enhance negative prompt
        
        Args:
            base_negative: User-provided negative prompt
            avoid_quality: Include quality-related negative terms
            
        Returns:
            Full negative prompt
        """
        
        default_negative = "(worst quality, low quality, normal quality:1.5), blurry, pixelated, ugly"
        
        if avoid_quality:
            negative_prompt = default_negative
            if base_negative:
                negative_prompt += f", {base_negative}"
        else:
            negative_prompt = base_negative
        
        return negative_prompt
    
    def split_prompt_and_args(self, input_text: str) -> Tuple[str, dict]:
        """
        Parse prompt for embedded arguments
        Example: "a cat --style photorealistic --quality high"
        
        Args:
            input_text: Raw input from user
            
        Returns:
            (clean_prompt: str, args: dict)
        """
        
        args = {
            "style": None,
            "quality_level": "high",
            "num_steps": 50,
            "guidance_scale": 7.5,
        }
        
        tokens = input_text.split()
        prompt_tokens = []
        
        i = 0
        while i < len(tokens):
            if tokens[i].startswith("--"):
                arg_name = tokens[i][2:]  # Remove --
                if i + 1 < len(tokens) and not tokens[i + 1].startswith("--"):
                    arg_value = tokens[i + 1]
                    
                    # Map argument names
                    if arg_name == "style":
                        args["style"] = arg_value.lower()
                    elif arg_name == "quality":
                        args["quality_level"] = arg_value.lower()
                    elif arg_name == "steps":
                        try:
                            args["num_steps"] = int(arg_value)
                        except ValueError:
                            pass
                    elif arg_name == "guidance":
                        try:
                            args["guidance_scale"] = float(arg_value)
                        except ValueError:
                            pass
                    
                    i += 2
                else:
                    i += 1
            else:
                prompt_tokens.append(tokens[i])
                i += 1
        
        clean_prompt = " ".join(prompt_tokens)
        return clean_prompt, args
    
    def generate_prompt_metadata(self, original_prompt: str,
                                enhanced_prompt: str,
                                negative_prompt: str,
                                style: str,
                                quality_level: str) -> dict:
        """
        Generate metadata about the prompt
        
        Args:
            original_prompt: User's original input
            enhanced_prompt: Processed/enhanced prompt
            negative_prompt: Negative prompt used
            style: Style applied
            quality_level: Quality level used
            
        Returns:
            Dictionary with prompt metadata
        """
        
        return {
            "original_prompt": original_prompt,
            "enhanced_prompt": enhanced_prompt,
            "negative_prompt": negative_prompt,
            "style": style,
            "quality_level": quality_level,
            "prompt_length": len(enhanced_prompt),
        }


# Example usage
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    processor = PromptProcessor()
    
    # Test prompt enhancement
    prompt = "a beautiful sunset over mountains"
    enhanced = processor.enhance_prompt(prompt, style="photorealistic", quality_level="ultra")
    print(f"Enhanced: {enhanced}")
    
    # Test safety check
    test_prompt = "a cute cat playing with yarn"
    is_safe, reason = processor.is_prompt_safe(test_prompt)
    print(f"Safe: {is_safe}, Reason: {reason}")
    
    # Test negative prompt
    negative = processor.create_negative_prompt()
    print(f"Negative: {negative}")
