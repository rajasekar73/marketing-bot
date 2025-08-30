import os
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

class Config:
    """Configuration class for Binance Futures Bot"""
    
    # Binance API Configuration
    API_KEY = os.getenv('BINANCE_API_KEY', '')
    API_SECRET = os.getenv('BINANCE_API_SECRET', '')
    BASE_URL = 'https://fapi.binance.com'  # Futures API URL
    TESTNET = os.getenv('BINANCE_TESTNET', 'true').lower() == 'true'
    
    # Bot Configuration
    DEFAULT_LEVERAGE = int(os.getenv('DEFAULT_LEVERAGE', '1'))
    MAX_RETRIES = int(os.getenv('MAX_RETRIES', '3'))
    RETRY_DELAY = float(os.getenv('RETRY_DELAY', '1.0'))
    
    # Logging Configuration
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = 'bot.log'
    LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    # Trading Configuration
    DEFAULT_QUANTITY_PRECISION = 3
    DEFAULT_PRICE_PRECISION = 2
    MIN_ORDER_SIZE = 5.0  # Minimum order size in USDT
    
    @classmethod
    def setup_logging(cls):
        """Setup logging configuration"""
        logging.basicConfig(
            level=getattr(logging, cls.LOG_LEVEL),
            format=cls.LOG_FORMAT,
            handlers=[
                logging.FileHandler(cls.LOG_FILE),
                logging.StreamHandler()
            ]
        )
        return logging.getLogger('BinanceBot')
    
    @classmethod
    def validate_config(cls):
        """Validate configuration settings"""
        if not cls.API_KEY or not cls.API_SECRET:
            raise ValueError("API_KEY and API_SECRET must be set in environment variables")
        
        if cls.DEFAULT_LEVERAGE < 1 or cls.DEFAULT_LEVERAGE > 125:
            raise ValueError("DEFAULT_LEVERAGE must be between 1 and 125")
        
        return True 