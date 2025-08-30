from typing import Dict, Any, Optional
import logging
from .client import BinanceFuturesClient
from .utils import (
    validate_symbol, validate_quantity, validate_side, 
    log_order_action, ValidationError, format_quantity
)

logger = logging.getLogger('BinanceBot')

class MarketOrders:
    """Market Orders implementation for Binance Futures"""
    
    def __init__(self, client: BinanceFuturesClient):
        """Initialize MarketOrders with Binance client"""
        self.client = client
        logger.info("MarketOrders module initialized")
    
    def place_market_buy(self, symbol: str, quantity: float, 
                        reduce_only: bool = False) -> Dict[str, Any]:
        """
        Place a market buy order
        
        Args:
            symbol: Trading symbol (e.g., 'BTCUSDT')
            quantity: Order quantity
            reduce_only: Whether this order should only reduce position
            
        Returns:
            Order response from Binance
        """
        try:
            # Validate inputs
            validate_symbol(symbol)
            validate_quantity(quantity)
            
            logger.info(f"Placing market buy order: {symbol} - {quantity}")
            
            # Place the order
            result = self.client.place_market_order(
                symbol=symbol,
                side='BUY',
                quantity=quantity,
                reduce_only=reduce_only
            )
            
            logger.info(f"Market buy order placed successfully: {result['orderId']}")
            return result
            
        except ValidationError as e:
            logger.error(f"Validation error in market buy: {e}")
            raise
        except Exception as e:
            logger.error(f"Error placing market buy order: {e}")
            raise
    
    def place_market_sell(self, symbol: str, quantity: float,
                         reduce_only: bool = False) -> Dict[str, Any]:
        """
        Place a market sell order
        
        Args:
            symbol: Trading symbol (e.g., 'BTCUSDT')
            quantity: Order quantity
            reduce_only: Whether this order should only reduce position
            
        Returns:
            Order response from Binance
        """
        try:
            # Validate inputs
            validate_symbol(symbol)
            validate_quantity(quantity)
            
            logger.info(f"Placing market sell order: {symbol} - {quantity}")
            
            # Place the order
            result = self.client.place_market_order(
                symbol=symbol,
                side='SELL',
                quantity=quantity,
                reduce_only=reduce_only
            )
            
            logger.info(f"Market sell order placed successfully: {result['orderId']}")
            return result
            
        except ValidationError as e:
            logger.error(f"Validation error in market sell: {e}")
            raise
        except Exception as e:
            logger.error(f"Error placing market sell order: {e}")
            raise
    
    def place_market_order_by_value(self, symbol: str, side: str, 
                                   notional_value: float) -> Dict[str, Any]:
        """
        Place a market order by notional value (USDT amount)
        
        Args:
            symbol: Trading symbol (e.g., 'BTCUSDT')
            side: 'BUY' or 'SELL'
            notional_value: Order value in USDT
            
        Returns:
            Order response from Binance
        """
        try:
            # Validate inputs
            validate_symbol(symbol)
            validate_side(side)
            
            if notional_value <= 0:
                raise ValidationError("Notional value must be greater than 0")
            
            # Get current market price
            current_price = self.client.get_mark_price(symbol)
            
            # Calculate quantity based on notional value
            quantity = notional_value / current_price
            
            # Get symbol info for precision
            symbol_info = self.client.get_symbol_info(symbol)
            if symbol_info:
                # Find quantity precision from symbol info
                quantity_precision = 3  # Default
                for filter_info in symbol_info['filters']:
                    if filter_info['filterType'] == 'LOT_SIZE':
                        step_size = float(filter_info['stepSize'])
                        quantity_precision = len(str(step_size).split('.')[-1]) if '.' in str(step_size) else 0
                        break
                
                # Round quantity to proper precision
                quantity = round(quantity, quantity_precision)
            
            logger.info(f"Placing market order by value: {symbol} {side} - {notional_value} USDT")
            
            # Place the order
            result = self.client.place_market_order(
                symbol=symbol,
                side=side.upper(),
                quantity=quantity
            )
            
            logger.info(f"Market order by value placed successfully: {result['orderId']}")
            return result
            
        except ValidationError as e:
            logger.error(f"Validation error in market order by value: {e}")
            raise
        except Exception as e:
            logger.error(f"Error placing market order by value: {e}")
            raise
    
    def close_position(self, symbol: str) -> Dict[str, Any]:
        """
        Close an existing position with a market order
        
        Args:
            symbol: Trading symbol (e.g., 'BTCUSDT')
            
        Returns:
            Order response from Binance
        """
        try:
            # Validate symbol
            validate_symbol(symbol)
            
            # Get current position
            positions = self.client.get_position_info(symbol)
            
            if not positions:
                raise ValidationError(f"No position found for {symbol}")
            
            position = positions[0]
            position_amt = float(position['positionAmt'])
            
            if position_amt == 0:
                logger.info(f"No position to close for {symbol}")
                return {'message': 'No position to close'}
            
            # Determine side based on position
            side = 'SELL' if position_amt > 0 else 'BUY'
            quantity = abs(position_amt)
            
            logger.info(f"Closing position: {symbol} {side} - {quantity}")
            
            # Place market order to close position
            result = self.client.place_market_order(
                symbol=symbol,
                side=side,
                quantity=quantity,
                reduce_only=True
            )
            
            logger.info(f"Position closed successfully: {result['orderId']}")
            return result
            
        except ValidationError as e:
            logger.error(f"Validation error in close position: {e}")
            raise
        except Exception as e:
            logger.error(f"Error closing position: {e}")
            raise
    
    def get_order_status(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Get status of a specific order
        
        Args:
            symbol: Trading symbol
            order_id: Order ID
            
        Returns:
            Order status information
        """
        try:
            validate_symbol(symbol)
            
            status = self.client.get_order_status(symbol, order_id)
            logger.info(f"Order status retrieved: {order_id} - {status['status']}")
            return status
            
        except Exception as e:
            logger.error(f"Error getting order status: {e}")
            raise
    
    def cancel_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Cancel a specific order
        
        Args:
            symbol: Trading symbol
            order_id: Order ID
            
        Returns:
            Cancellation response
        """
        try:
            validate_symbol(symbol)
            
            result = self.client.cancel_order(symbol, order_id)
            logger.info(f"Order cancelled successfully: {order_id}")
            return result
            
        except Exception as e:
            logger.error(f"Error cancelling order: {e}")
            raise
    
    def get_open_orders(self, symbol: str = None) -> list:
        """
        Get all open orders
        
        Args:
            symbol: Optional symbol filter
            
        Returns:
            List of open orders
        """
        try:
            if symbol:
                validate_symbol(symbol)
            
            orders = self.client.get_open_orders(symbol)
            logger.info(f"Retrieved {len(orders)} open orders")
            return orders
            
        except Exception as e:
            logger.error(f"Error getting open orders: {e}")
            raise 