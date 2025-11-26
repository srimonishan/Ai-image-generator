"""
Streamlit Web Interface for AI Image Generator
Run with: streamlit run app.py
"""

import streamlit as st
import logging
from pathlib import Path
import sys
import time
from PIL import Image

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.model_manager import ModelManager
from src.prompt_processor import PromptProcessor
from src.image_processor import ImageProcessor
from config.config import (
    DEVICE, MODEL_CONFIG, DEFAULT_GENERATION_PARAMS,
    STREAMLIT_CONFIG, OUTPUT_DIR, MODELS_DIR,
    ENABLE_WATERMARK, WATERMARK_TEXT, WATERMARK_OPACITY
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configure Streamlit page
st.set_page_config(
    page_title=STREAMLIT_CONFIG["page_title"],
    page_icon=STREAMLIT_CONFIG["page_icon"],
    layout=STREAMLIT_CONFIG["layout"],
    initial_sidebar_state=STREAMLIT_CONFIG["initial_sidebar_state"],
)

# Custom CSS for better UI
st.markdown("""
    <style>
    .main {
        padding-top: 0rem;
    }
    .stApp {
        background-color: #f8f9fa;
    }
    h1 {
        color: #2c3e50;
        text-align: center;
        margin-bottom: 2rem;
    }
    .stButton > button {
        width: 100%;
        background-color: #3498db;
        color: white;
        border-radius: 8px;
        padding: 12px;
        font-weight: bold;
    }
    .stButton > button:hover {
        background-color: #2980b9;
    }
    </style>
    """, unsafe_allow_html=True)

# Initialize session state
if "model_manager" not in st.session_state:
    st.session_state.model_manager = None
if "model_loaded" not in st.session_state:
    st.session_state.model_loaded = False
if "generated_images" not in st.session_state:
    st.session_state.generated_images = []

# Header
st.title("🎨 AI Image Generator")
st.markdown("---")

# Sidebar for settings
with st.sidebar:
    st.header("⚙️ Configuration")
    
    # Device info
    with st.expander("📊 Device Information", expanded=False):
        st.write(f"**Device:** {DEVICE}")
        st.write(f"**Model:** {MODEL_CONFIG['primary_model']}")
        if DEVICE == "cuda":
            import torch
            st.write(f"**GPU:** {torch.cuda.get_device_name(0)}")
    
    # Model loading
    st.subheader("Model Setup")
    if st.button("🔄 Load Model", key="load_model"):
        with st.spinner("Loading model... This may take a few minutes on first load"):
            try:
                st.session_state.model_manager = ModelManager(
                    model_id=MODEL_CONFIG["primary_model"],
                    device=DEVICE
                )
                st.session_state.model_manager.load_model(
                    cache_dir=MODELS_DIR,
                    enable_attention_slicing=(DEVICE == "cpu")
                )
                st.session_state.model_loaded = True
                st.success("✅ Model loaded successfully!")
                logger.info("Model loaded successfully")
            except Exception as e:
                st.error(f"❌ Error loading model: {e}")
                logger.error(f"Error loading model: {e}")
    
    if st.session_state.model_loaded:
        st.success("✅ Model is loaded and ready!")
        if st.button("🗑️ Unload Model"):
            st.session_state.model_manager.clear_cache()
            st.session_state.model_loaded = False
            st.success("Model unloaded from memory")

# Main content area
if not st.session_state.model_loaded:
    st.warning("⚠️ Please load the model first using the sidebar button.")
    st.info("""
    **Getting Started:**
    1. Click the "Load Model" button in the sidebar
    2. Wait for the model to load (first time takes 5-10 minutes)
    3. Enter your prompt and generate images
    """)
else:
    # Create tabs for different sections
    tab1, tab2, tab3 = st.tabs(["Generate", "Gallery", "Help"])
    
    with tab1:
        st.header("🖼️ Image Generation")
        
        # Prompt input
        prompt = st.text_area(
            "Enter your prompt:",
            placeholder="e.g., A serene lake surrounded by mountains at sunset, highly detailed, 4K",
            height=100,
            help="Describe what you want to generate"
        )
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Style & Quality")
            style = st.selectbox(
                "Select Style:",
                ["None", "photorealistic", "artistic", "cartoon", "scifi", "fantasy", "anime"],
                help="Choose a visual style for your image"
            )
            quality = st.selectbox(
                "Quality Level:",
                ["low", "medium", "high", "ultra"],
                help="Higher quality = longer generation time"
            )
        
        with col2:
            st.subheader("Generation Parameters")
            num_images = st.slider(
                "Number of Images:",
                min_value=1,
                max_value=4,
                value=1,
                help="Generate multiple variations"
            )
            num_steps = st.slider(
                "Inference Steps:",
                min_value=20,
                max_value=100,
                value=DEFAULT_GENERATION_PARAMS["num_inference_steps"],
                step=5,
                help="More steps = better quality but slower"
            )
            guidance_scale = st.slider(
                "Guidance Scale:",
                min_value=1.0,
                max_value=20.0,
                value=DEFAULT_GENERATION_PARAMS["guidance_scale"],
                step=0.5,
                help="How closely to follow the prompt"
            )
        
        # Advanced options
        with st.expander("🔧 Advanced Options"):
            negative_prompt = st.text_area(
                "Negative Prompt (what to avoid):",
                value=DEFAULT_GENERATION_PARAMS.get("negative_prompt", ""),
                height=80,
                help="Specify things you don't want in the image"
            )
            
            height = st.slider("Height:", 256, 768, 512, 64)
            width = st.slider("Width:", 256, 768, 512, 64)
            
            seed = st.number_input("Seed (0 = random):", value=0, min_value=0)
            use_watermark = st.checkbox("Add Watermark", value=ENABLE_WATERMARK)
        
        # Generate button
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            generate_button = st.button(
                "✨ Generate Images",
                key="generate",
                use_container_width=True
            )
        
        if generate_button:
            if not prompt.strip():
                st.error("❌ Please enter a prompt first!")
            else:
                try:
                    # Initialize processors
                    prompt_processor = PromptProcessor()
                    image_processor = ImageProcessor(output_dir=OUTPUT_DIR)
                    
                    # Check prompt safety
                    is_safe, safety_reason = prompt_processor.is_prompt_safe(prompt)
                    
                    if not is_safe:
                        st.error(f"❌ {safety_reason}")
                    else:
                        with st.spinner(f"🎨 Generating {num_images} image(s)... This may take a while"):
                            # Enhance prompt
                            enhanced_prompt = prompt_processor.enhance_prompt(
                                prompt,
                                style=None if style == "None" else style,
                                quality_level=quality
                            )
                            
                            # Create negative prompt
                            full_negative = prompt_processor.create_negative_prompt(
                                negative_prompt if negative_prompt.strip() else ""
                            )
                            
                            # Generate images
                            start_time = time.time()
                            
                            images = st.session_state.model_manager.generate_images(
                                prompt=enhanced_prompt,
                                negative_prompt=full_negative,
                                num_inference_steps=num_steps,
                                guidance_scale=guidance_scale,
                                height=height,
                                width=width,
                                num_images_per_prompt=num_images,
                                seed=seed if seed > 0 else None,
                            )
                            
                            generation_time = time.time() - start_time
                            
                            # Save images
                            st.session_state.generated_images = []
                            for idx, image in enumerate(images):
                                # Add watermark if requested
                                if use_watermark:
                                    image = image_processor.add_watermark(
                                        image,
                                        text=WATERMARK_TEXT,
                                        opacity=WATERMARK_OPACITY
                                    )
                                
                                st.session_state.generated_images.append({
                                    "image": image,
                                    "prompt": prompt,
                                    "enhanced_prompt": enhanced_prompt,
                                    "index": idx,
                                })
                            
                            # Save to disk
                            save_results = image_processor.save_batch(
                                images=[img["image"] for img in st.session_state.generated_images],
                                prompt=prompt,
                                format="png",
                                add_watermark=False,  # Already watermarked
                                metadata={
                                    "style": style,
                                    "quality": quality,
                                    "num_steps": num_steps,
                                    "guidance_scale": guidance_scale,
                                    "generation_time": generation_time,
                                }
                            )
                            
                            st.success(f"✅ Generated {len(images)} image(s) in {generation_time:.2f} seconds!")
                            
                except Exception as e:
                    st.error(f"❌ Error during generation: {e}")
                    logger.error(f"Error during generation: {e}")
        
        # Display generated images
        if st.session_state.generated_images:
            st.markdown("---")
            st.subheader("📸 Generated Images")
            
            # Display images in grid
            cols = st.columns(2)
            for idx, img_data in enumerate(st.session_state.generated_images):
                with cols[idx % 2]:
                    st.image(img_data["image"], use_column_width=True)
                    
                    # Download button
                    from io import BytesIO
                    buf = BytesIO()
                    img_data["image"].save(buf, format="PNG")
                    buf.seek(0)
                    
                    st.download_button(
                        label=f"📥 Download Image {idx + 1}",
                        data=buf,
                        file_name=f"generated_image_{idx + 1}.png",
                        mime="image/png",
                        key=f"download_{idx}",
                        use_container_width=True
                    )
                    
                    # Metadata
                    with st.expander("📝 Image Details"):
                        st.write(f"**Original Prompt:** {img_data['prompt']}")
                        st.write(f"**Enhanced Prompt:** {img_data['enhanced_prompt']}")
    
    with tab2:
        st.header("🎨 Gallery")
        
        image_processor = ImageProcessor(output_dir=OUTPUT_DIR)
        gallery_metadata = image_processor.get_gallery_metadata()
        
        if gallery_metadata:
            st.info(f"Showing {len(gallery_metadata)} generated image(s)")
            
            for idx, metadata in enumerate(gallery_metadata):
                with st.expander(f"📸 Image {idx + 1} - {metadata.get('timestamp', 'Unknown')}"):
                    if "image_path" in metadata:
                        try:
                            image = Image.open(metadata["image_path"])
                            st.image(image, use_column_width=True)
                        except:
                            pass
                    
                    st.json(metadata)
        else:
            st.info("📭 No generated images yet. Start generating!")
    
    with tab3:
        st.header("❓ Help & Tips")
        
        st.markdown("""
        ### 📝 Prompt Engineering Tips
        
        **Best Practices:**
        - Be **specific and descriptive**
        - Include **style keywords**: "oil painting", "photograph", "digital art"
        - Add **quality modifiers**: "4K", "highly detailed", "professional"
        - Use **art styles**: "Van Gogh style", "cyberpunk", "minimalist"
        - Mention **composition**: "centered", "wide angle", "macro photography"
        
        **Example Prompts:**
        
        1. **Landscape:**
           "A serene mountain landscape at golden hour, misty peaks, alpine lake, highly detailed, 4K photography"
        
        2. **Portrait:**
           "Portrait of a professional woman, studio lighting, sharp focus, photorealistic, 4K"
        
        3. **Fantasy:**
           "Fantasy castle on a floating island, magical waterfalls, glowing crystals, oil painting style, masterpiece"
        
        4. **Abstract:**
           "Abstract geometric patterns, vibrant colors, minimalist, modern art"
        
        5. **Sci-Fi:**
           "Futuristic cyberpunk city, neon lights, flying cars, dystopian atmosphere, 4K"
        
        ### ⚙️ Parameter Guide
        
        - **Inference Steps**: 20-30 (fast), 50 (balanced), 70-100 (high quality)
        - **Guidance Scale**: 1-5 (more creative), 7.5 (balanced), 10-15 (strict to prompt)
        - **Height/Width**: 512x512 (standard), 768x768 (higher quality), maintain aspect ratios
        
        ### ⚠️ Limitations
        
        - Generation time: 1-5 minutes per image depending on hardware
        - Best on GPU; CPU will be much slower
        - Memory intensive (requires 6GB+ VRAM for optimal performance)
        - Watermark applied to all images
        
        ### 🔒 Ethical Use
        
        - Don't generate copyrighted character likenesses
        - Respect intellectual property
        - Use responsibly and transparently
        - Generated images are marked with watermarks
        """)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center'>
    <p>🤖 AI Image Generator | Powered by Stable Diffusion 2.1</p>
    <p><small>Open-source project | Images watermarked to indicate AI origin</small></p>
</div>
""", unsafe_allow_html=True)
