# Architecture & Design

## System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   User Interfaces                        │
│  ┌──────────────────┐          ┌────────────────────┐  │
│  │  Streamlit Web   │          │   CLI Interface    │  │
│  │      (app.py)    │          │  (generate.py)     │  │
│  └────────┬─────────┘          └────────┬───────────┘  │
└───────────┼──────────────────────────────┼──────────────┘
            │                              │
            └──────────────┬───────────────┘
                           │
┌──────────────────────────▼──────────────────────────────┐
│                Orchestration Layer                      │
│  ┌────────────────────────────────────────────────────┐│
│  │         Prompt Processor (prompt_processor.py)    ││
│  │  • Prompt enhancement                             ││
│  │  • Safety & content filtering                     ││
│  │  • Negative prompt generation                     ││
│  └────────────────────────────────────────────────────┘│
└──────────────────┬──────────────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────────────┐
│                Core Processing Layer                    │
│  ┌────────────────────────────────────────────────────┐│
│  │       Model Manager (model_manager.py)           ││
│  │  • Stable Diffusion 2.1 Pipeline                 ││
│  │  • GPU/CPU device management                     ││
│  │  • Inference optimization                        ││
│  └────────────────────────────────────────────────────┘│
└──────────────────┬──────────────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────────────┐
│              Output & Storage Layer                    │
│  ┌────────────────────────────────────────────────────┐│
│  │      Image Processor (image_processor.py)         ││
│  │  • Watermarking                                   ││
│  │  • Metadata management                           ││
│  │  • Format conversion (PNG/JPEG)                  ││
│  └────────────────────────────────────────────────────┘│
└──────────────────┬──────────────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────────────┐
│              Storage & Persistence                     │
│  ┌────────────────────────────────────────────────────┐│
│  │    Filesystem Storage                             ││
│  │  • ./outputs/images/    (generated images)       ││
│  │  • ./outputs/metadata/  (image metadata JSON)    ││
│  └────────────────────────────────────────────────────┘│
└────────────────────────────────────────────────────────┘
```

## Component Details

### 1. Model Manager (`src/model_manager.py`)

**Responsibility**: Manage ML model lifecycle

**Key Methods**:
- `load_model()` - Initialize Stable Diffusion pipeline
- `generate_images()` - Run inference
- `get_device_info()` - Report hardware status
- `clear_cache()` - Free GPU memory

**Design Patterns**:
- Singleton pattern for model instance
- Lazy loading (loads on first use)
- Context manager support for resource cleanup

### 2. Prompt Processor (`src/prompt_processor.py`)

**Responsibility**: Enhance and validate text prompts

**Key Methods**:
- `is_prompt_safe()` - Content filtering
- `enhance_prompt()` - Add quality descriptors
- `create_negative_prompt()` - Generate avoidance prompts
- `split_prompt_and_args()` - Parse CLI arguments

**Features**:
- Profanity detection
- Inappropriate content filtering
- Automatic quality enhancement
- Style template application

### 3. Image Processor (`src/image_processor.py`)

**Responsibility**: Handle image output and metadata

**Key Methods**:
- `save_image()` - Save with metadata
- `add_watermark()` - Apply watermark
- `save_batch()` - Save multiple images
- `get_gallery_metadata()` - Retrieve image history

**Features**:
- Automatic watermarking
- JSON metadata persistence
- Multi-format export (PNG/JPEG)
- Metadata retrieval for gallery

### 4. Web Interface (`ui/app.py`)

**Responsibility**: User-facing Streamlit application

**Features**:
- Real-time parameter adjustment
- Progress indication
- Image preview & download
- Gallery view of previous generations
- Help & documentation

**Architecture**:
- Session state management for model persistence
- Multi-tab interface (Generate/Gallery/Help)
- Sidebar configuration panel

### 5. CLI Interface (`generate.py`)

**Responsibility**: Command-line access for scripting

**Features**:
- Argument parsing
- Batch processing
- Error handling
- Logging

## Data Flow

### Image Generation Flow

```
1. User Input
   ├─ Web: Form submission via Streamlit
   └─ CLI: Command-line arguments

2. Prompt Processing
   ├─ Safety Check (is prompt safe?)
   ├─ Enhancement (add descriptors)
   └─ Negative Prompt Creation

3. Model Inference
   ├─ Device Selection (GPU/CPU)
   ├─ Scheduler Setup
   └─ Diffusion Process (iterative denoising)

4. Image Post-Processing
   ├─ Watermarking
   ├─ Format Conversion
   └─ Metadata Creation

5. Storage & Output
   ├─ Image File (PNG/JPEG)
   ├─ Metadata (JSON)
   └─ User Display/Download
```

## Key Design Decisions

### 1. Model Selection: Stable Diffusion 2.1
**Why?**
- ✅ Open-source and free to use
- ✅ Can run locally on consumer hardware
- ✅ Active community support
- ✅ Well-integrated with Hugging Face ecosystem
- ✅ FP16 optimization for GPU efficiency

### 2. Framework: PyTorch
**Why?**
- ✅ Native CUDA support
- ✅ Better GPU utilization
- ✅ Stable Diffusion optimized for PyTorch
- ✅ Larger ecosystem for optimizations
- ⚖️ TensorFlow would add complexity

### 3. UI: Streamlit
**Why?**
- ✅ Rapid development
- ✅ Interactive widgets out of box
- ✅ Built-in caching for efficiency
- ✅ No frontend/backend split needed
- ✅ Easy deployment

### 4. Local Processing
**Why?**
- ✅ Complete privacy (no data leaves device)
- ✅ No API rate limits
- ✅ Free to use (no subscription)
- ⚖️ Requires significant local computation

## Performance Optimization Strategies

### GPU Optimization
```
┌─────────────────────────────┐
│  1. FP16 Precision          │ (-50% memory, ~2x speed)
│  2. Attention Slicing       │ (-70% memory, ~20% slower)
│  3. Model Caching           │ (avoid reload)
│  4. Memory-efficient Scheduler
│  5. Channels Last Format    │ (improved CUDA kernels)
└─────────────────────────────┘
```

### CPU Optimization
```
┌─────────────────────────────┐
│  1. Attention Slicing       │ (required)
│  2. FP32 (no FP16 support)  │
│  3. Smaller model variant   │
│  4. Reduced resolution      │
│  5. Fewer inference steps   │
└─────────────────────────────┘
```

## Safety Architecture

```
┌─────────────────────────────────────┐
│    Safety Pipeline                  │
├─────────────────────────────────────┤
│                                     │
│  1. Keyword Filtering               │
│     • Check against inappropriate   │
│       keywords list                 │
│                                     │
│  2. Profanity Detection             │
│     • Using better-profanity        │
│     • Censoring detected content    │
│                                     │
│  3. Content Policies                │
│     • No explicit content           │
│     • No hate speech                │
│     • No violence/gore              │
│                                     │
│  4. Watermarking                    │
│     • Mark all generated images     │
│     • Transparent watermark         │
│     • Indicate AI origin            │
│                                     │
└─────────────────────────────────────┘
```

## Scalability Considerations

### Future Improvements

1. **Multi-GPU Support**
   - Distributed inference across GPUs
   - Batch processing optimization

2. **Model Quantization**
   - INT8 quantization for edge devices
   - Reduced memory footprint

3. **Caching Layer**
   - Cache frequently generated images
   - Redis for distributed caching

4. **Async Processing**
   - Queue-based image generation
   - WebSocket for real-time updates

5. **API Server**
   - RESTful API for integration
   - Rate limiting and authentication

## Testing Strategy

### Unit Tests
- Model Manager functionality
- Prompt Processor validation
- Image Processor operations

### Integration Tests
- End-to-end generation
- File I/O operations
- Metadata persistence

### Performance Tests
- Generation time benchmarks
- Memory usage profiling
- GPU utilization monitoring

## Deployment Architecture

### Local Deployment
```
User Machine
├─ Python Environment
├─ PyTorch + CUDA (optional)
├─ Stable Diffusion Model (~5GB)
└─ Generated outputs
```

### Cloud Deployment (Future)
```
Cloud Server
├─ GPU Instance (NVIDIA)
├─ Docker Container
├─ Model Cache
├─ API Server
└─ Distributed Storage
```

## Configuration Management

```
config/config.py (hardcoded)
    ↓
Environment Variables (.env)
    ↓
Runtime Parameters (CLI args / UI)
    ↓
Final Configuration
```

Priority: Runtime > Environment > Hardcoded

## Error Handling Strategy

```
┌─────────────────────────────────┐
│  Error Detection                │
├─────────────────────────────────┤
│                                 │
│  GPU OOM → Fallback to CPU     │
│  Model Download Fail → Retry    │
│  Invalid Prompt → Reject        │
│  File Permission → Create dir   │
│  Disk Full → Cleanup old files  │
│                                 │
└─────────────────────────────────┘
```

## Security Considerations

1. **Content Filtering**
   - Prevent NSFW content generation
   - Block harmful prompts

2. **Input Validation**
   - Sanitize all user inputs
   - Prevent injection attacks

3. **File System Security**
   - Restrict output directory access
   - Validate file paths

4. **Model Security**
   - Verify model authenticity from Hugging Face
   - Cache locally to prevent tampering

---

**Last Updated**: November 2025
