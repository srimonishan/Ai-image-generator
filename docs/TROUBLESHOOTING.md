# Troubleshooting Guide

## Common Issues and Solutions

### 1. CUDA/GPU Issues

#### Problem: "CUDA out of memory"
```
RuntimeError: CUDA out of memory. Tried to allocate X.XXX GiB
```

**Solutions:**
- Reduce image dimensions: 512×512 → 256×256
- Reduce inference steps: 50 → 30
- Reduce number of images
- Close other GPU-using applications
- Restart the application to clear cache

#### Problem: "CUDA is not available"
```
torch.cuda.is_available() returns False
```

**Solutions:**
```bash
# Check CUDA installation
nvidia-smi

# If nvidia-smi doesn't work, install NVIDIA drivers
# Ubuntu:
sudo apt-get install nvidia-driver-XXX

# Reinstall PyTorch with CUDA support
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

### 2. Model Loading Issues

#### Problem: "Model download fails"
**Solutions:**
```bash
# Manually download model
python -c "from diffusers import StableDiffusionPipeline; StableDiffusionPipeline.from_pretrained('stabilityai/stable-diffusion-2-1', cache_dir='./models')"

# Clear cache and retry
rm -rf ~/.cache/huggingface/
```

#### Problem: "Model not found" / "Connection refused"
**Solutions:**
- Check internet connection
- Check Hugging Face status page
- Try pre-downloading model in offline mode

### 3. Installation Issues

#### Problem: "pip install fails"
**Solutions:**
```bash
# Update pip
pip install --upgrade pip

# Install wheel first
pip install wheel

# Retry requirements
pip install -r requirements.txt

# If specific package fails:
pip install torch==2.1.2 --no-cache-dir
```

#### Problem: "Python version incompatible"
**Solution:**
- Use Python 3.8 - 3.11
- Check version: `python --version`
- Create new virtual environment with compatible version

### 4. Web Interface (Streamlit) Issues

#### Problem: "streamlit command not found"
**Solutions:**
```bash
# Reinstall streamlit
pip install streamlit --upgrade

# Or run as module
python -m streamlit run ui/app.py
```

#### Problem: "Address already in use"
**Solutions:**
```bash
# Change port
streamlit run ui/app.py --server.port 8502

# Or kill existing process
lsof -ti:8501 | xargs kill -9  # Linux/Mac
netstat -ano | findstr :8501   # Windows
```

#### Problem: "Images not displaying"
- Wait for model to fully load
- Check browser console for errors
- Clear browser cache (Ctrl+Shift+Delete)

### 5. Generation Issues

#### Problem: "Generation is very slow"
**On GPU:**
- Verify CUDA is being used: Check console output
- Close other GPU applications
- Reduce image dimensions
- Use Euler scheduler (already set)

**On CPU:**
- This is expected (5-15 min per image)
- Consider using smaller model or renting cloud GPU
- Reduce steps to 30 for faster testing

#### Problem: "Low quality images"
**Solutions:**
1. Increase inference steps (50 → 75 → 100)
2. Improve prompt with more descriptors
3. Increase guidance scale (7.5 → 10-12)
4. Add quality keywords: "4K, highly detailed, professional"
5. Use negative prompt to avoid artifacts

#### Problem: "Image doesn't match prompt"
**Solutions:**
1. Rewrite prompt with different keywords
2. Reduce guidance scale (may be too strict)
3. Increase number of generations
4. Add specific style keywords
5. Use seed to find good variation

### 6. File/Output Issues

#### Problem: "Permission denied" when saving images
**Solutions:**
```bash
# Check folder permissions
ls -la outputs/

# Grant write permission
chmod 755 outputs/

# Run as appropriate user
sudo chown -R $USER:$USER outputs/
```

#### Problem: "Disk space full"
**Solutions:**
```bash
# Check disk space
df -h

# Clean old outputs (older than 30 days)
python -c "from src.image_processor import ImageProcessor; ImageProcessor().cleanup_old_files(30)"

# Or manually remove
rm -rf outputs/images/*
```

### 7. Memory Issues

#### Problem: "MemoryError" or "not enough memory"
**For GPU:**
- Model needs 6GB+ VRAM
- Generate at 512×512 resolution
- Set batch size to 1

**For CPU:**
- Need 32GB+ RAM
- Use lite model instead
- Reduce to 256×256 resolution

### 8. Content Filtering Issues

#### Problem: "Prompt rejected as inappropriate"
**Solution:**
- Rephrase your prompt
- Avoid explicit keywords
- Be more descriptive with alternatives

### 9. Metadata/Gallery Issues

#### Problem: "Gallery not showing images"
**Solutions:**
```bash
# Check metadata folder exists
ls -la outputs/metadata/

# Check JSON files are valid
cat outputs/metadata/image_*.json

# Regenerate metadata
```

### 10. Advanced Troubleshooting

#### Enable Debug Logging
```bash
# In Python script
import logging
logging.basicConfig(level=logging.DEBUG)

# Command line
python generate.py --prompt "test" 2>&1 | tee debug.log
```

#### Check System Info
```bash
# Python version
python --version

# PyTorch info
python -c "import torch; print(torch.__version__); print(torch.cuda.is_available())"

# Memory
free -h  # Linux
vm_stat  # Mac
wmic OS get TotalVisibleMemorySize  # Windows
```

#### Performance Profiling
```bash
# Check GPU usage during generation
nvidia-smi dmon

# Check CPU/Memory on Linux
htop

# Check CPU/Memory on Mac
top
```

## Getting Help

1. **Check this guide first** for your specific error
2. **Look at the logs**:
   - Streamlit: Check browser console and terminal
   - CLI: Check terminal output
3. **Search GitHub issues**
4. **Ask in discussions** with:
   - Error message (full traceback)
   - Your hardware specs
   - Steps to reproduce
   - What you've already tried

## Quick Reference

### Common Commands
```bash
# Reset everything
rm -rf ~/.cache/huggingface/
rm -rf outputs/
python generate.py --prompt "test"

# Update dependencies
pip install -r requirements.txt --upgrade

# Reinstall problematic package
pip install --force-reinstall torch==2.1.2

# Run with verbose output
python -u generate.py --prompt "test" 2>&1 | tee output.log
```

### Key Directories
- **Models Cache**: `~/.cache/huggingface/diffusers/`
- **Config**: `./config/config.py`
- **Generated Images**: `./outputs/images/`
- **Metadata**: `./outputs/metadata/`
- **Logs**: `./outputs/logs/`

---

**Last Updated**: November 2025
