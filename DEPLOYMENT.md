# Deployment Guide

## Local Deployment

### Windows

```cmd
# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run web interface
streamlit run ui/app.py

# Or run CLI
python generate.py --prompt "your prompt"
```

### macOS

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run web interface
streamlit run ui/app.py

# Or run CLI
python generate.py --prompt "your prompt"
```

### Linux (Ubuntu/Debian)

```bash
# Install Python dev tools if needed
sudo apt-get install python3-dev python3-venv

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# For GPU support (NVIDIA CUDA)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121

# Run web interface
streamlit run ui/app.py
```

## Docker Deployment

### Build Docker Image

```bash
docker build -t ai-image-gen .
```

### Run Container (GPU)

```bash
# With GPU support
docker run --gpus all -p 8501:8501 ai-image-gen

# Access at http://localhost:8501
```

### Run Container (CPU)

```bash
# CPU only
docker run -p 8501:8501 ai-image-gen
```

## Cloud Deployment

### Google Cloud Run

```bash
# Create requirements.txt with production dependencies
pip freeze > requirements.txt

# Create main.py that runs Streamlit
# Modify app.py to work with Cloud Run

# Deploy
gcloud run deploy ai-image-gen \
  --source . \
  --platform managed \
  --memory 16Gi \
  --timeout 3600 \
  --allow-unauthenticated
```

### AWS EC2

1. Launch EC2 instance (Ubuntu 22.04, GPU-enabled)
2. Connect and run:

```bash
# Install dependencies
sudo apt-get update
sudo apt-get install -y python3-pip python3-venv git

# Clone project
git clone <your-repo>
cd ai-image-gen

# Setup
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Install NVIDIA drivers and CUDA (if GPU instance)
# Follow NVIDIA documentation

# Run
streamlit run ui/app.py
```

### Heroku

Not recommended due to:
- Model size > 500MB (Heroku slug limit)
- GPU not available (CPU too slow)
- Memory constraints (model + runtime)

Better alternatives: Railway, Render, or self-hosted.

## Production Considerations

### Security

```python
# Add authentication
import streamlit as st

@st.cache_resource
def check_password():
    """Returns True if password correct"""
    if "password_correct" not in st.session_state:
        st.session_state.password_correct = False
    
    if st.session_state.password_correct:
        return True
    
    password = st.text_input("Enter password:", type="password")
    if password == "your-secure-password":
        st.session_state.password_correct = True
        return True
    
    return False

if not check_password():
    st.stop()

# Rest of app
```

### Rate Limiting

```python
import time
from collections import defaultdict

MAX_REQUESTS_PER_HOUR = 10

user_requests = defaultdict(list)

def is_rate_limited(user_id):
    """Check if user has exceeded rate limit"""
    now = time.time()
    user_requests[user_id] = [
        req_time for req_time in user_requests[user_id]
        if now - req_time < 3600  # Keep last hour
    ]
    
    if len(user_requests[user_id]) >= MAX_REQUESTS_PER_HOUR:
        return True
    
    user_requests[user_id].append(now)
    return False
```

### Monitoring

```bash
# Setup logging
mkdir -p logs

# Monitor with systemd service
sudo nano /etc/systemd/system/image-gen.service
```

```ini
[Unit]
Description=AI Image Generator
After=network.target

[Service]
User=www-data
WorkingDirectory=/home/user/ai-image-gen
Environment="PATH=/home/user/ai-image-gen/venv/bin"
ExecStart=/home/user/ai-image-gen/venv/bin/streamlit run ui/app.py --server.port 8501
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable image-gen
sudo systemctl start image-gen
sudo systemctl status image-gen
```

## Performance Optimization

### 1. Model Caching

Already implemented in code:
- Models cached in `.cache/huggingface/`
- Avoid re-downloads

### 2. Inference Optimization

```python
# Use in config.py
USE_FP16 = True  # 2x faster on GPU
ENABLE_ATTENTION_SLICING = True  # On CPU: required
```

### 3. Batch Processing

```bash
# Process multiple images efficiently
python -c "
from src.model_manager import ModelManager
from config.config import MODEL_CONFIG, DEVICE, MODELS_DIR

manager = ModelManager(MODEL_CONFIG['primary_model'], DEVICE)
manager.load_model(MODELS_DIR)

# Generate 4 images in succession
for i in range(4):
    images = manager.generate_images('prompt')
"
```

## Troubleshooting Deployment

### Model Download Fails in Cloud

```bash
# Pre-download model locally first
python -c "from diffusers import StableDiffusionPipeline; StableDiffusionPipeline.from_pretrained('stabilityai/stable-diffusion-2-1')"

# Include in Docker
COPY .cache/huggingface/ /root/.cache/huggingface/
```

### GPU Memory Issues in Production

```python
# Use smaller model
MODEL_CONFIG = {
    "primary_model": "stabilityai/stable-diffusion-2-1-small",
}

# Enable memory optimization
ENABLE_ATTENTION_SLICING = True
```

### Cold Start Optimization

```python
# Pre-load model on startup
@st.cache_resource
def get_model():
    manager = ModelManager()
    manager.load_model()
    return manager

# Warm up before user request
model = get_model()
```

## Scaling for Multiple Users

### 1. Queue-Based System

```python
# Use Celery + Redis
from celery import Celery
import redis

app = Celery('image_gen')
r = redis.Redis()

@app.task
def generate_image(prompt):
    # Long-running task
    return generate_and_save(prompt)

# Web interface queues request
result = generate_image.delay(prompt)
```

### 2. Load Balancing

```bash
# Run multiple Streamlit instances behind Nginx
# nginx.conf
upstream streamlit {
    server 127.0.0.1:8501;
    server 127.0.0.1:8502;
    server 127.0.0.1:8503;
}

server {
    listen 80;
    location / {
        proxy_pass http://streamlit;
    }
}
```

### 3. Distributed Processing

- Use Kubernetes for scaling
- Distribute model across GPUs
- Implement model sharding

## Monitoring Checklist

- [ ] Error logs being written
- [ ] Disk space monitored
- [ ] GPU memory usage monitored
- [ ] Request latency tracked
- [ ] Uptime monitoring enabled
- [ ] Backups of generated images
- [ ] Rate limiting working
- [ ] CORS headers correct
- [ ] Security headers set
- [ ] Model updates scheduled

## Backup & Recovery

```bash
# Backup generated images
tar -czf backup_images_$(date +%Y%m%d).tar.gz outputs/

# Backup metadata
cp -r outputs/metadata/ metadata_backup_$(date +%Y%m%d)/

# Backup configuration
cp config/config.py config_backup_$(date +%Y%m%d).py
```

## Health Checks

```python
@app.route('/health')
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "model_loaded": model_loaded,
        "gpu_available": torch.cuda.is_available(),
        "disk_free_gb": get_disk_free(),
    }
```

---

**Last Updated**: November 2025
