#!/usr/bin/env python3
"""
Test script to verify Binance Futures Order Bot installation
This script checks if all dependencies are installed correctly
"""

import sys
import importlib

def test_imports():
    """Test if all required packages can be imported"""
    
    required_packages = [
        'binance',
        'requests',
        'dotenv',
        'pandas',
        'numpy',
        'colorama',
        'tabulate',
        'schedule',
        'websocket'
    ]
    
    print("Testing package imports...")
    
    for package in required_packages:
        try:
            importlib.import_module(package)
            print(f"✓ {package}")
        except ImportError as e:
            print(f"✗ {package}: {e}")
            return False
    
    return True

def test_local_modules():
    """Test if local modules can be imported"""
    
    print("\nTesting local module imports...")
    
    try:
        # Add src to path
        sys.path.insert(0, 'src')
        
        # Test imports
        import config
        print("✓ config")
        
        import utils
        print("✓ utils")
        
        import client
        print("✓ client")
        
        import market_orders
        print("✓ market_orders")
        
        import limit_orders
        print("✓ limit_orders")
        
        import bot
        print("✓ bot")
        
        import cli
        print("✓ cli")
        
        # Test advanced modules
        from advanced import stop_limit, oco, twap, grid
        print("✓ advanced modules")
        
        return True
        
    except ImportError as e:
        print(f"✗ Local module import failed: {e}")
        return False

def test_configuration():
    """Test configuration setup"""
    
    print("\nTesting configuration...")
    
    try:
        from src.config import Config
        
        # Test config attributes
        assert hasattr(Config, 'API_KEY')
        assert hasattr(Config, 'API_SECRET')
        assert hasattr(Config, 'TESTNET')
        assert hasattr(Config, 'DEFAULT_LEVERAGE')
        
        print("✓ Configuration class structure")
        
        # Test logging setup
        logger = Config.setup_logging()
        assert logger is not None
        print("✓ Logging setup")
        
        return True
        
    except Exception as e:
        print(f"✗ Configuration test failed: {e}")
        return False

def test_validation():
    """Test validation functions"""
    
    print("\nTesting validation functions...")
    
    try:
        from src.utils import (
            validate_symbol, validate_quantity, validate_price,
            validate_side, ValidationError
        )
        
        # Test symbol validation
        assert validate_symbol("BTCUSDT") == True
        try:
            validate_symbol("INVALID")
            assert False, "Should have raised ValidationError"
        except ValidationError:
            pass
        print("✓ Symbol validation")
        
        # Test quantity validation
        assert validate_quantity(1.0) == True
        try:
            validate_quantity(-1.0)
            assert False, "Should have raised ValidationError"
        except ValidationError:
            pass
        print("✓ Quantity validation")
        
        # Test price validation
        assert validate_price(50000.0) == True
        try:
            validate_price(-1.0)
            assert False, "Should have raised ValidationError"
        except ValidationError:
            pass
        print("✓ Price validation")
        
        # Test side validation
        assert validate_side("BUY") == True
        assert validate_side("SELL") == True
        try:
            validate_side("INVALID")
            assert False, "Should have raised ValidationError"
        except ValidationError:
            pass
        print("✓ Side validation")
        
        return True
        
    except Exception as e:
        print(f"✗ Validation test failed: {e}")
        return False

def main():
    """Run all tests"""
    
    print("Binance Futures Order Bot - Installation Test")
    print("=" * 50)
    
    tests = [
        ("Package Imports", test_imports),
        ("Local Modules", test_local_modules),
        ("Configuration", test_configuration),
        ("Validation", test_validation)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{test_name}:")
        try:
            if test_func():
                passed += 1
                print(f"✓ {test_name} passed")
            else:
                print(f"✗ {test_name} failed")
        except Exception as e:
            print(f"✗ {test_name} failed with exception: {e}")
    
    print("\n" + "=" * 50)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Installation is successful.")
        print("\nNext steps:")
        print("1. Copy env_example.txt to .env")
        print("2. Add your Binance API credentials to .env")
        print("3. Run: python main.py")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        print("\nTroubleshooting:")
        print("1. Install missing packages: pip install -r requirements.txt")
        print("2. Check Python version (requires 3.8+)")
        print("3. Ensure all files are in the correct directory structure")

if __name__ == "__main__":
    main()
