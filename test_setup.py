"""
Test script to validate the AI Image Generator setup
Run: python test_setup.py
"""

import sys
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def test_imports():
    """Test if all required packages are installed"""
    logger.info("Testing imports...")
    
    required_packages = {
        'torch': 'PyTorch',
        'torchvision': 'TorchVision',
        'diffusers': 'Diffusers',
        'transformers': 'Transformers',
        'PIL': 'Pillow',
        'streamlit': 'Streamlit',
        'better_profanity': 'Better Profanity',
        'numpy': 'NumPy',
    }
    
    missing = []
    for module, name in required_packages.items():
        try:
            __import__(module)
            logger.info(f"✓ {name}")
        except ImportError:
            logger.error(f"✗ {name} not installed")
            missing.append(module)
    
    return len(missing) == 0

def test_gpu():
    """Test GPU/CUDA availability"""
    logger.info("\nTesting GPU support...")
    
    try:
        import torch
        if torch.cuda.is_available():
            logger.info(f"✓ GPU available: {torch.cuda.get_device_name(0)}")
            memory_gb = torch.cuda.get_device_properties(0).total_memory / 1e9
            logger.info(f"  GPU Memory: {memory_gb:.1f} GB")
            return True
        else:
            logger.warning("✓ CUDA not available (will use CPU)")
            return True
    except Exception as e:
        logger.error(f"✗ GPU test failed: {e}")
        return False

def test_directories():
    """Test if project directories exist"""
    logger.info("\nTesting directory structure...")
    
    required_dirs = [
        'src',
        'ui',
        'config',
        'outputs',
        'models',
        'docs',
    ]
    
    all_exist = True
    for dir_name in required_dirs:
        path = Path(__file__).parent / dir_name
        if path.exists():
            logger.info(f"✓ {dir_name}/")
        else:
            logger.error(f"✗ {dir_name}/ missing")
            all_exist = False
    
    return all_exist

def test_files():
    """Test if required files exist"""
    logger.info("\nTesting required files...")
    
    required_files = [
        'requirements.txt',
        'README.md',
        'generate.py',
        'ui/app.py',
        'src/model_manager.py',
        'src/prompt_processor.py',
        'src/image_processor.py',
        'config/config.py',
    ]
    
    all_exist = True
    for file_name in required_files:
        path = Path(__file__).parent / file_name
        if path.exists():
            logger.info(f"✓ {file_name}")
        else:
            logger.error(f"✗ {file_name} missing")
            all_exist = False
    
    return all_exist

def test_config():
    """Test configuration"""
    logger.info("\nTesting configuration...")
    
    try:
        sys.path.insert(0, str(Path(__file__).parent))
        from config.config import DEVICE, MODEL_CONFIG
        logger.info(f"✓ Device: {DEVICE}")
        logger.info(f"✓ Model: {MODEL_CONFIG['primary_model']}")
        return True
    except Exception as e:
        logger.error(f"✗ Config loading failed: {e}")
        return False

def test_modules():
    """Test if modules can be imported"""
    logger.info("\nTesting module imports...")
    
    sys.path.insert(0, str(Path(__file__).parent))
    
    modules_to_test = [
        ('src.model_manager', 'ModelManager'),
        ('src.prompt_processor', 'PromptProcessor'),
        ('src.image_processor', 'ImageProcessor'),
    ]
    
    all_ok = True
    for module_name, class_name in modules_to_test:
        try:
            module = __import__(module_name, fromlist=[class_name])
            logger.info(f"✓ {module_name}.{class_name}")
        except Exception as e:
            logger.error(f"✗ {module_name}: {e}")
            all_ok = False
    
    return all_ok

def main():
    """Run all tests"""
    logger.info("=" * 60)
    logger.info("AI Image Generator - Setup Test")
    logger.info("=" * 60)
    
    tests = [
        ("Directory Structure", test_directories),
        ("Required Files", test_files),
        ("Python Imports", test_imports),
        ("Configuration", test_config),
        ("Custom Modules", test_modules),
        ("GPU Support", test_gpu),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            logger.error(f"Test {test_name} failed with error: {e}")
            results.append((test_name, False))
    
    logger.info("\n" + "=" * 60)
    logger.info("Test Results Summary")
    logger.info("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        logger.info(f"{status}: {test_name}")
    
    logger.info(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        logger.info("\n✓ All tests passed! You're ready to go!")
        logger.info("\nNext steps:")
        logger.info("1. streamlit run ui/app.py")
        logger.info("2. Or: python generate.py --prompt 'your prompt here'")
        return 0
    else:
        logger.error("\n✗ Some tests failed. Please check the errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
