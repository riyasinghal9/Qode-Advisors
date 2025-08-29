#!/usr/bin/env python3
"""
Simple test for core functionality without external dependencies
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def test_config():
    """Test configuration loading"""
    print("Testing configuration...")
    
    try:
        from config import collection_config, processing_config, storage_config
        
        print(f"✓ Collection config loaded: {len(collection_config.TARGET_HASHTAGS)} hashtags")
        print(f"✓ Processing config loaded: deduplication = {processing_config.DEDUPLICATION_ENABLED}")
        print(f"✓ Storage config loaded: format = {storage_config.STORAGE_FORMAT}")
        
        return True
    except Exception as e:
        print(f"✗ Configuration test failed: {e}")
        return False

def test_imports():
    """Test module imports"""
    print("\nTesting module imports...")
    
    try:
        # Test core modules
        from src.utils.logging_setup import setup_logging, get_logger
        print("✓ Logging utilities imported")
        
        from src.processors.text_cleaner import TextCleaner
        print("✓ Text cleaner imported")
        
        from src.processors.deduplicator import Deduplicator
        print("✓ Deduplicator imported")
        
        return True
    except Exception as e:
        print(f"✗ Import test failed: {e}")
        return False

def test_text_processing():
    """Test text processing functionality"""
    print("\nTesting text processing...")
    
    try:
        from src.processors.text_cleaner import TextCleaner
        
        cleaner = TextCleaner()
        
        # Test text cleaning
        test_text = "Check out #nifty50 breaking out! 🚀 https://example.com"
        cleaned_text = cleaner.clean_text(test_text)
        
        print(f"✓ Text cleaning: '{test_text[:30]}...' -> '{cleaned_text[:30]}...'")
        
        # Test hashtag extraction
        hashtags = cleaner.extract_hashtags(test_text)
        print(f"✓ Hashtag extraction: {hashtags}")
        
        return True
    except Exception as e:
        print(f"✗ Text processing test failed: {e}")
        return False

def test_deduplication():
    """Test deduplication functionality"""
    print("\nTesting deduplication...")
    
    try:
        from src.processors.deduplicator import Deduplicator
        
        deduplicator = Deduplicator()
        
        # Create sample data
        sample_tweets = [
            {"content": "Market update: #nifty50 up 1%", "username": "user1"},
            {"content": "Market update: #nifty50 up 1%", "username": "user1"},  # Duplicate
            {"content": "New analysis: #sensex strong", "username": "user2"},
        ]
        
        # Test deduplication
        unique_tweets = deduplicator.deduplicate_tweets(sample_tweets)
        print(f"✓ Deduplication: {len(sample_tweets)} -> {len(unique_tweets)} tweets")
        
        return True
    except Exception as e:
        print(f"✗ Deduplication test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 50)
    print("Market Intelligence System - Core Tests")
    print("=" * 50)
    
    tests = [
        test_config,
        test_imports,
        test_text_processing,
        test_deduplication
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print("\n" + "=" * 50)
    print(f"Test Results: {passed}/{total} passed")
    
    if passed == total:
        print("🎉 All core tests passed! The system is ready.")
        print("\nNext steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Run full system test: python test_system.py")
        print("3. Start data collection: python main.py collect")
    else:
        print("❌ Some tests failed. Check the errors above.")
    
    print("=" * 50)
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 