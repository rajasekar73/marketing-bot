from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException
import logging
import time
from typing import Dict, Any, Optional
from .config import Config
from .utils import retry_on_error, log_order_action

logger = logging.getLogger('BinanceBot')

class BinanceFuturesClient:
    """Wrapper for Binance Futures API client with enhanced error handling and logging"""
    
    def __init__(self, api_key: str = None, api_secret: str = None, testnet: bool = True):
        """Initialize Binance Futures client"""
        self.api_key = api_key or Config.API_KEY
        self.api_secret = api_secret or Config.API_SECRET
        self.testnet = testnet
        
        if not self.api_key or not self.api_secret:
            raise ValueError("API key and secret are required")
        
        # Initialize Binance client
        self.client = Client(self.api_key, self.api_secret, testnet=self.testnet)
        self.futures_client = self.client.futures
        
        logger.info(f"Binance Futures client initialized (Testnet: {self.testnet})")
    
    @retry_on_error(max_retries=3, delay=1.0)
    def get_account_info(self) -> Dict[str, Any]:
        """Get account information"""
        try:
            account_info = self.futures_client.account()
            logger.info("Account information retrieved successfully")
            return account_info
        except BinanceAPIException as e:
            logger.error(f"Failed to get account info: {e}")
            raise
    
    @retry_on_error(max_retries=3, delay=1.0)
    def get_exchange_info(self) -> Dict[str, Any]:
        """Get exchange information including symbol details"""
        try:
            exchange_info = self.futures_client.exchange_info()
            logger.info("Exchange information retrieved successfully")
            return exchange_info
        except BinanceAPIException as e:
            logger.error(f"Failed to get exchange info: {e}")
            raise
    
    def get_symbol_info(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get specific symbol information"""
        try:
            exchange_info = self.get_exchange_info()
            for symbol_info in exchange_info['symbols']:
                if symbol_info['symbol'] == symbol:
                    return symbol_info
            return None
        except Exception as e:
            logger.error(f"Failed to get symbol info for {symbol}: {e}")
            return None
    
    @retry_on_error(max_retries=3, delay=1.0)
    def get_mark_price(self, symbol: str) -> float:
        """Get current mark price for a symbol"""
        try:
            mark_price = self.futures_client.mark_price(symbol=symbol)
            return float(mark_price['markPrice'])
        except BinanceAPIException as e:
            logger.error(f"Failed to get mark price for {symbol}: {e}")
            raise
    
    @retry_on_error(max_retries=3, delay=1.0)
    def get_klines(self, symbol: str, interval: str = '1m', limit: int = 100) -> list:
        """Get kline/candlestick data"""
        try:
            klines = self.futures_client.klines(symbol=symbol, interval=interval, limit=limit)
            return klines
        except BinanceAPIException as e:
            logger.error(f"Failed to get klines for {symbol}: {e}")
            raise
    
    @retry_on_error(max_retries=3, delay=1.0)
    def set_leverage(self, symbol: str, leverage: int) -> Dict[str, Any]:
        """Set leverage for a symbol"""
        try:
            result = self.futures_client.change_leverage(symbol=symbol, leverage=leverage)
            logger.info(f"Leverage set to {leverage}x for {symbol}")
            return result
        except BinanceAPIException as e:
            logger.error(f"Failed to set leverage for {symbol}: {e}")
            raise
    
    @retry_on_error(max_retries=3, delay=1.0)
    def place_market_order(self, symbol: str, side: str, quantity: float, 
                          reduce_only: bool = False) -> Dict[str, Any]:
        """Place a market order"""
        try:
            order_data = {
                'symbol': symbol,
                'side': side.upper(),
                'type': 'MARKET',
                'quantity': quantity,
                'reduceOnly': reduce_only
            }
            
            log_order_action('placement', order_data)
            
            result = self.futures_client.futures_create_order(**order_data)
            
            log_order_action('placement', order_data, result)
            logger.info(f"Market order placed successfully: {result['orderId']}")
            
            return result
        except BinanceAPIException as e:
            logger.error(f"Failed to place market order: {e}")
            raise
        except BinanceOrderException as e:
            logger.error(f"Order validation failed: {e}")
            raise
    
    @retry_on_error(max_retries=3, delay=1.0)
    def place_limit_order(self, symbol: str, side: str, quantity: float, price: float,
                         time_in_force: str = 'GTC', reduce_only: bool = False) -> Dict[str, Any]:
        """Place a limit order"""
        try:
            order_data = {
                'symbol': symbol,
                'side': side.upper(),
                'type': 'LIMIT',
                'timeInForce': time_in_force,
                'quantity': quantity,
                'price': price,
                'reduceOnly': reduce_only
            }
            
            log_order_action('placement', order_data)
            
            result = self.futures_client.futures_create_order(**order_data)
            
            log_order_action('placement', order_data, result)
            logger.info(f"Limit order placed successfully: {result['orderId']}")
            
            return result
        except BinanceAPIException as e:
            logger.error(f"Failed to place limit order: {e}")
            raise
        except BinanceOrderException as e:
            logger.error(f"Order validation failed: {e}")
            raise
    
    @retry_on_error(max_retries=3, delay=1.0)
    def place_stop_limit_order(self, symbol: str, side: str, quantity: float, 
                              price: float, stop_price: float, time_in_force: str = 'GTC',
                              reduce_only: bool = False) -> Dict[str, Any]:
        """Place a stop-limit order"""
        try:
            order_data = {
                'symbol': symbol,
                'side': side.upper(),
                'type': 'STOP_MARKET',
                'quantity': quantity,
                'stopPrice': stop_price,
                'reduceOnly': reduce_only
            }
            
            log_order_action('placement', order_data)
            
            result = self.futures_client.futures_create_order(**order_data)
            
            log_order_action('placement', order_data, result)
            logger.info(f"Stop-limit order placed successfully: {result['orderId']}")
            
            return result
        except BinanceAPIException as e:
            logger.error(f"Failed to place stop-limit order: {e}")
            raise
        except BinanceOrderException as e:
            logger.error(f"Order validation failed: {e}")
            raise
    
    @retry_on_error(max_retries=3, delay=1.0)
    def cancel_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """Cancel an existing order"""
        try:
            result = self.futures_client.futures_cancel_order(symbol=symbol, orderId=order_id)
            logger.info(f"Order {order_id} cancelled successfully")
            return result
        except BinanceAPIException as e:
            logger.error(f"Failed to cancel order {order_id}: {e}")
            raise
    
    @retry_on_error(max_retries=3, delay=1.0)
    def get_order_status(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """Get order status"""
        try:
            order_status = self.futures_client.futures_get_order(symbol=symbol, orderId=order_id)
            return order_status
        except BinanceAPIException as e:
            logger.error(f"Failed to get order status for {order_id}: {e}")
            raise
    
    @retry_on_error(max_retries=3, delay=1.0)
    def get_open_orders(self, symbol: str = None) -> list:
        """Get open orders"""
        try:
            if symbol:
                open_orders = self.futures_client.futures_get_open_orders(symbol=symbol)
            else:
                open_orders = self.futures_client.futures_get_open_orders()
            return open_orders
        except BinanceAPIException as e:
            logger.error(f"Failed to get open orders: {e}")
            raise
    
    @retry_on_error(max_retries=3, delay=1.0)
    def get_position_info(self, symbol: str = None) -> list:
        """Get position information"""
        try:
            if symbol:
                positions = self.futures_client.futures_position_information(symbol=symbol)
            else:
                positions = self.futures_client.futures_position_information()
            return positions
        except BinanceAPIException as e:
            logger.error(f"Failed to get position info: {e}")
            raise
    
    def test_connection(self) -> bool:
        """Test API connection"""
        try:
            self.get_account_info()
            logger.info("API connection test successful")
            return True
        except Exception as e:
            logger.error(f"API connection test failed: {e}")
            return False 