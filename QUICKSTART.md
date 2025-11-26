# Quick Start Guide

## ⚡ 5-Minute Setup

### Step 1: Clone & Setup (2 minutes)
```bash
cd /run/media/monishan/hdd/Ml\ intern
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Step 2: Run Web Interface (1 minute)
```bash
streamlit run ui/app.py
```

### Step 3: Generate Image (2 minutes)
1. Open browser to `http://localhost:8501`
2. Click "Load Model" in sidebar (first time: 5-10 min)
3. Enter prompt: "a beautiful sunset over mountains"
4. Click "Generate Images"
5. Download result!

---

## 🎯 Common Use Cases

### Case 1: Generate Single Image
```bash
python generate.py --prompt "a cute robot"
```

### Case 2: High Quality Generation
```bash
python generate.py \
  --prompt "portrait of a woman" \
  --style photorealistic \
  --quality ultra \
  --steps 75 \
  --guidance 8
```

### Case 3: Generate Multiple Variations
```bash
python generate.py \
  --prompt "landscape" \
  --num-images 3 \
  --seed 42  # reproducible
```

### Case 4: Batch Process Multiple Prompts
```bash
cat > prompts.txt << EOF
a sunset
a futuristic city
abstract art
EOF

while read prompt; do
  python generate.py --prompt "$prompt"
done < prompts.txt
```

---

## 🆘 Troubleshooting Quick Fixes

| Issue | Solution |
|-------|----------|
| CUDA out of memory | Reduce resolution: `--width 384 --height 384` |
| Very slow | Check GPU with: `nvidia-smi` |
| Model won't load | `rm -rf ~/.cache/huggingface/` |
| Port 8501 in use | `streamlit run ui/app.py --server.port 8502` |

---

## 📚 Next Steps

- Read [README.md](README.md) for complete documentation
- Check [TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) for issues
- See [ADVANCED.md](docs/ADVANCED.md) for advanced features
