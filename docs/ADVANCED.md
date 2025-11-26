# Advanced Configuration & Usage

## Custom Model Configuration

### Using Different Models

Edit `config/config.py`:

```python
MODEL_CONFIG = {
    # For lower memory systems
    "primary_model": "stabilityai/stable-diffusion-2-1-small",
    
    # For high quality
    "primary_model": "stabilityai/stable-diffusion-2-1",
    
    # For faster generation on GPU
    "primary_model": "runwayml/stable-diffusion-v1-5",
}
```

### Available Models
- `stabilityai/stable-diffusion-2-1` (5GB) - Best quality
- `stabilityai/stable-diffusion-2-1-small` (1.5GB) - Faster, lower memory
- `runwayml/stable-diffusion-v1-5` (4GB) - Good balance
- `stabilityai/stable-diffusion-xl-base-1.0` (6GB) - Higher resolution (experimental)

## Memory Optimization

### GPU Optimization

```python
# In config/config.py
USE_FP16 = True  # Use half precision (faster, less memory)
ENABLE_ATTENTION_SLICING = True  # Trade speed for memory
```

### Advanced GPU Settings

```python
# model_manager.py - Add after loading
self.pipe.enable_attention_slicing()
self.pipe.unet = self.pipe.unet.to(memory_format=torch.channels_last)

# For multiple GPUs
self.pipe = torch.nn.DataParallel(self.pipe)
```

## Batch Processing

### Generate Multiple Images Automatically

```python
from src.model_manager import ModelManager
from src.prompt_processor import PromptProcessor
from src.image_processor import ImageProcessor

manager = ModelManager()
manager.load_model()

prompts = [
    "a sunset over mountains",
    "a futuristic city",
    "abstract geometric art",
]

processor = PromptProcessor()
image_processor = ImageProcessor()

for prompt in prompts:
    enhanced = processor.enhance_prompt(prompt)
    images = manager.generate_images(enhanced, num_images_per_prompt=2)
    image_processor.save_batch(images, prompt)
```

### Batch Script

```bash
# Create batch_prompts.txt
a sunset over mountains
a futuristic city
abstract geometric art

# Process all prompts
while IFS= read -r prompt; do
    python generate.py --prompt "$prompt"
done < batch_prompts.txt
```

## Fine-tuning & Custom Training

### Dreambooth Fine-tuning (Advanced)

```bash
# Install diffusers training utilities
pip install diffusers[torch] accelerate transformers

# Fine-tune on custom images
python -m diffusers.scripts.train_dreambooth \
  --pretrained_model_name_or_path="stabilityai/stable-diffusion-2-1" \
  --instance_data_dir="./my_images" \
  --output_dir="./my_model" \
  --instance_prompt="a photo of a [V] person"
```

## LoRA (Low-Rank Adaptation)

### Using LoRA for Specific Styles

```python
from diffusers import DiffusionPipeline, LoraLoaderMixin

# Load model with LoRA
pipeline = DiffusionPipeline.from_pretrained("stabilityai/stable-diffusion-2-1")
pipeline.load_lora_weights("path/to/lora")

# Generate with style
images = pipeline(prompt="a cat in [STYLE]").images
```

## API Server Setup

### Flask API Server

Create `api_server.py`:

```python
from flask import Flask, request, jsonify
from src.model_manager import ModelManager
from src.prompt_processor import PromptProcessor
import base64
from io import BytesIO

app = Flask(__name__)
manager = ModelManager()
manager.load_model()
processor = PromptProcessor()

@app.route('/generate', methods=['POST'])
def generate():
    data = request.json
    prompt = data.get('prompt')
    num_steps = data.get('steps', 50)
    
    is_safe, reason = processor.is_prompt_safe(prompt)
    if not is_safe:
        return jsonify({"error": reason}), 400
    
    enhanced = processor.enhance_prompt(prompt)
    images = manager.generate_images(
        enhanced,
        num_inference_steps=num_steps
    )
    
    # Convert to base64
    img_buffer = BytesIO()
    images[0].save(img_buffer, format='PNG')
    img_base64 = base64.b64encode(img_buffer.getvalue()).decode()
    
    return jsonify({"image": img_base64})

if __name__ == '__main__':
    app.run(debug=False, port=5000)
```

Run with:
```bash
python api_server.py

# Test
curl -X POST http://localhost:5000/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt": "a cat"}'
```

## Docker Deployment

### Dockerfile

```dockerfile
FROM pytorch/pytorch:2.1.0-cuda12.1-runtime-ubuntu22.04

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "ui/app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

### Build and Run

```bash
# Build image
docker build -t ai-image-gen .

# Run container
docker run --gpus all -p 8501:8501 ai-image-gen
```

## Performance Tuning

### Scheduler Optimization

```python
from diffusers import DPMSolverMultistepScheduler, DDIMScheduler

# Faster but lower quality
pipeline.scheduler = DDIMScheduler.from_config(pipeline.scheduler.config)

# Better quality but slower
pipeline.scheduler = DPMSolverMultistepScheduler.from_config(
    pipeline.scheduler.config
)
```

### Compilation (PyTorch 2.0+)

```python
# Enable TorchScript compilation (experimental)
self.pipe.unet = torch.compile(self.pipe.unet)
```

## Integration Examples

### Telegram Bot

```python
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes
from src.model_manager import ModelManager

manager = ModelManager()
manager.load_model()

async def generate_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    prompt = " ".join(context.args)
    images = manager.generate_images(prompt)
    await update.message.reply_photo(images[0])

application = Application.builder().token("YOUR_TOKEN").build()
application.add_handler(CommandHandler("generate", generate_command))
application.run_polling()
```

### Discord Bot

```python
import discord
from src.model_manager import ModelManager

class ImageGenBot(discord.Client):
    def __init__(self):
        super().__init__()
        self.manager = ModelManager()
        self.manager.load_model()
    
    async def on_message(self, message):
        if message.author == self.client.user:
            return
        
        if message.content.startswith('!generate'):
            prompt = message.content[10:]
            images = self.manager.generate_images(prompt)
            # Send image to Discord
```

## Monitoring & Logging

### Advanced Logging Setup

```python
# logging_config.py
import logging
from logging.handlers import RotatingFileHandler

def setup_logging():
    logger = logging.getLogger()
    
    # File handler
    file_handler = RotatingFileHandler(
        'logs/app.log',
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5
    )
    
    # Console handler
    console_handler = logging.StreamHandler()
    
    # Formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    logger.setLevel(logging.INFO)
```

## Performance Metrics

### Measure Generation Speed

```python
import time
from statistics import mean

def benchmark_generation(prompts, num_runs=3):
    times = []
    
    for _ in range(num_runs):
        for prompt in prompts:
            start = time.time()
            manager.generate_images(prompt)
            times.append(time.time() - start)
    
    print(f"Average: {mean(times):.2f}s")
    print(f"Min: {min(times):.2f}s")
    print(f"Max: {max(times):.2f}s")

benchmark_generation(["test prompt 1", "test prompt 2"])
```

## Environment Variables

Create `.env` file:

```bash
# Hardware
DEVICE=cuda
USE_FP16=true

# Model
MODEL_ID=stabilityai/stable-diffusion-2-1
CACHE_DIR=./models

# Generation
DEFAULT_STEPS=50
DEFAULT_GUIDANCE=7.5
MAX_IMAGES=4

# Output
OUTPUT_DIR=./outputs
ENABLE_WATERMARK=true

# Logging
LOG_LEVEL=INFO
```

Use in code:

```python
from dotenv import load_dotenv
import os

load_dotenv()
DEVICE = os.getenv('DEVICE', 'cuda')
```

---

**Last Updated**: November 2025
