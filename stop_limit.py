from typing import Dict, Any, Optional
import logging
from ..client import BinanceFuturesClient
from ..utils import (
    validate_symbol, validate_quantity, validate_price, validate_side,
    log_order_action, ValidationError
)

logger = logging.getLogger('BinanceBot')

class StopLimitOrders:
    """Stop-Limit Orders implementation for Binance Futures"""
    
    def __init__(self, client: BinanceFuturesClient):
        """Initialize StopLimitOrders with Binance client"""
        self.client = client
        logger.info("StopLimitOrders module initialized")
    
    def place_stop_limit_buy(self, symbol: str, quantity: float, price: float, 
                            stop_price: float, time_in_force: str = 'GTC',
                            reduce_only: bool = False) -> Dict[str, Any]:
        """
        Place a stop-limit buy order
        
        Args:
            symbol: Trading symbol (e.g., 'BTCUSDT')
            quantity: Order quantity
            price: Limit price (execution price)
            stop_price: Stop price (trigger price)
            time_in_force: Time in force (GTC, IOC, FOK, GTX)
            reduce_only: Whether this order should only reduce position
            
        Returns:
            Order response from Binance
        """
        try:
            # Validate inputs
            validate_symbol(symbol)
            validate_quantity(quantity)
            validate_price(price)
            validate_price(stop_price)
            
            if stop_price <= price:
                raise ValidationError("Stop price must be greater than limit price for buy orders")
            
            logger.info(f"Placing stop-limit buy order: {symbol} - {quantity} @ {price} "
                       f"(stop: {stop_price})")
            
            # Place the order
            result = self.client.futures_client.futures_create_order(
                symbol=symbol,
                side='BUY',
                type='STOP_LIMIT',
                timeInForce=time_in_force,
                quantity=quantity,
                price=price,
                stopPrice=stop_price,
                reduceOnly=reduce_only
            )
            
            log_order_action('placement', {
                'symbol': symbol,
                'side': 'BUY',
                'type': 'STOP_LIMIT',
                'quantity': quantity,
                'price': price,
                'stopPrice': stop_price
            }, result)
            
            logger.info(f"Stop-limit buy order placed successfully: {result['orderId']}")
            return result
            
        except ValidationError as e:
            logger.error(f"Validation error in stop-limit buy: {e}")
            raise
        except Exception as e:
            logger.error(f"Error placing stop-limit buy order: {e}")
            raise
    
    def place_stop_limit_sell(self, symbol: str, quantity: float, price: float,
                             stop_price: float, time_in_force: str = 'GTC',
                             reduce_only: bool = False) -> Dict[str, Any]:
        """
        Place a stop-limit sell order
        
        Args:
            symbol: Trading symbol (e.g., 'BTCUSDT')
            quantity: Order quantity
            price: Limit price (execution price)
            stop_price: Stop price (trigger price)
            time_in_force: Time in force (GTC, IOC, FOK, GTX)
            reduce_only: Whether this order should only reduce position
            
        Returns:
            Order response from Binance
        """
        try:
            # Validate inputs
            validate_symbol(symbol)
            validate_quantity(quantity)
            validate_price(price)
            validate_price(stop_price)
            
            if stop_price >= price:
                raise ValidationError("Stop price must be less than limit price for sell orders")
            
            logger.info(f"Placing stop-limit sell order: {symbol} - {quantity} @ {price} "
                       f"(stop: {stop_price})")
            
            # Place the order
            result = self.client.futures_client.futures_create_order(
                symbol=symbol,
                side='SELL',
                type='STOP_LIMIT',
                timeInForce=time_in_force,
                quantity=quantity,
                price=price,
                stopPrice=stop_price,
                reduceOnly=reduce_only
            )
            
            log_order_action('placement', {
                'symbol': symbol,
                'side': 'SELL',
                'type': 'STOP_LIMIT',
                'quantity': quantity,
                'price': price,
                'stopPrice': stop_price
            }, result)
            
            logger.info(f"Stop-limit sell order placed successfully: {result['orderId']}")
            return result
            
        except ValidationError as e:
            logger.error(f"Validation error in stop-limit sell: {e}")
            raise
        except Exception as e:
            logger.error(f"Error placing stop-limit sell order: {e}")
            raise
    
    def place_stop_loss_limit(self, symbol: str, quantity: float, 
                             stop_loss_price: float, limit_price: float,
                             reduce_only: bool = True) -> Dict[str, Any]:
        """
        Place a stop-loss limit order
        
        Args:
            symbol: Trading symbol (e.g., 'BTCUSDT')
            quantity: Order quantity
            stop_loss_price: Stop loss trigger price
            limit_price: Limit execution price
            reduce_only: Whether this order should only reduce position
            
        Returns:
            Order response from Binance
        """
        try:
            # Validate inputs
            validate_symbol(symbol)
            validate_quantity(quantity)
            validate_price(stop_loss_price)
            validate_price(limit_price)
            
            # For stop-loss, limit price should be below stop price
            if limit_price >= stop_loss_price:
                raise ValidationError("Limit price must be below stop price for stop-loss orders")
            
            logger.info(f"Placing stop-loss limit order: {symbol} - {quantity} "
                       f"(stop: {stop_loss_price}, limit: {limit_price})")
            
            # Place the order
            result = self.client.futures_client.futures_create_order(
                symbol=symbol,
                side='SELL',
                type='STOP_LIMIT',
                timeInForce='GTC',
                quantity=quantity,
                price=limit_price,
                stopPrice=stop_loss_price,
                reduceOnly=reduce_only
            )
            
            log_order_action('placement', {
                'symbol': symbol,
                'side': 'SELL',
                'type': 'STOP_LIMIT',
                'quantity': quantity,
                'price': limit_price,
                'stopPrice': stop_loss_price
            }, result)
            
            logger.info(f"Stop-loss limit order placed successfully: {result['orderId']}")
            return result
            
        except ValidationError as e:
            logger.error(f"Validation error in stop-loss limit: {e}")
            raise
        except Exception as e:
            logger.error(f"Error placing stop-loss limit order: {e}")
            raise
    
    def place_take_profit_limit(self, symbol: str, quantity: float,
                               take_profit_price: float, limit_price: float,
                               reduce_only: bool = True) -> Dict[str, Any]:
        """
        Place a take-profit limit order
        
        Args:
            symbol: Trading symbol (e.g., 'BTCUSDT')
            quantity: Order quantity
            take_profit_price: Take profit trigger price
            limit_price: Limit execution price
            reduce_only: Whether this order should only reduce position
            
        Returns:
            Order response from Binance
        """
        try:
            # Validate inputs
            validate_symbol(symbol)
            validate_quantity(quantity)
            validate_price(take_profit_price)
            validate_price(limit_price)
            
            # For take-profit, limit price should be above stop price
            if limit_price <= take_profit_price:
                raise ValidationError("Limit price must be above stop price for take-profit orders")
            
            logger.info(f"Placing take-profit limit order: {symbol} - {quantity} "
                       f"(stop: {take_profit_price}, limit: {limit_price})")
            
            # Place the order
            result = self.client.futures_client.futures_create_order(
                symbol=symbol,
                side='SELL',
                type='TAKE_PROFIT_LIMIT',
                timeInForce='GTC',
                quantity=quantity,
                price=limit_price,
                stopPrice=take_profit_price,
                reduceOnly=reduce_only
            )
            
            log_order_action('placement', {
                'symbol': symbol,
                'side': 'SELL',
                'type': 'TAKE_PROFIT_LIMIT',
                'quantity': quantity,
                'price': limit_price,
                'stopPrice': take_profit_price
            }, result)
            
            logger.info(f"Take-profit limit order placed successfully: {result['orderId']}")
            return result
            
        except ValidationError as e:
            logger.error(f"Validation error in take-profit limit: {e}")
            raise
        except Exception as e:
            logger.error(f"Error placing take-profit limit order: {e}")
            raise
    
    def place_trailing_stop_limit(self, symbol: str, quantity: float,
                                 activation_price: float, callback_rate: float,
                                 reduce_only: bool = True) -> Dict[str, Any]:
        """
        Place a trailing stop limit order
        
        Args:
            symbol: Trading symbol (e.g., 'BTCUSDT')
            quantity: Order quantity
            activation_price: Price to activate trailing stop
            callback_rate: Trailing stop callback rate (percentage)
            reduce_only: Whether this order should only reduce position
            
        Returns:
            Order response from Binance
        """
        try:
            # Validate inputs
            validate_symbol(symbol)
            validate_quantity(quantity)
            validate_price(activation_price)
            
            if callback_rate <= 0 or callback_rate > 100:
                raise ValidationError("Callback rate must be between 0 and 100")
            
            logger.info(f"Placing trailing stop limit order: {symbol} - {quantity} "
                       f"(activation: {activation_price}, callback: {callback_rate}%)")
            
            # Place the order
            result = self.client.futures_client.futures_create_order(
                symbol=symbol,
                side='SELL',
                type='TRAILING_STOP_MARKET',
                quantity=quantity,
                activationPrice=activation_price,
                callbackRate=callback_rate,
                reduceOnly=reduce_only
            )
            
            log_order_action('placement', {
                'symbol': symbol,
                'side': 'SELL',
                'type': 'TRAILING_STOP_MARKET',
                'quantity': quantity,
                'activationPrice': activation_price,
                'callbackRate': callback_rate
            }, result)
            
            logger.info(f"Trailing stop limit order placed successfully: {result['orderId']}")
            return result
            
        except ValidationError as e:
            logger.error(f"Validation error in trailing stop limit: {e}")
            raise
        except Exception as e:
            logger.error(f"Error placing trailing stop limit order: {e}")
            raise
    
    def calculate_stop_limit_prices(self, symbol: str, side: str, 
                                   current_price: float, stop_offset_percent: float,
                                   limit_offset_percent: float) -> tuple:
        """
        Calculate stop and limit prices based on current price and offsets
        
        Args:
            symbol: Trading symbol
            side: 'BUY' or 'SELL'
            current_price: Current market price
            stop_offset_percent: Stop price offset percentage
            limit_offset_percent: Limit price offset percentage
            
        Returns:
            Tuple of (stop_price, limit_price)
        """
        try:
            validate_side(side)
            validate_price(current_price)
            
            if stop_offset_percent <= 0 or limit_offset_percent <= 0:
                raise ValidationError("Offset percentages must be greater than 0")
            
            if side.upper() == 'BUY':
                # For buy orders: stop price above current, limit price below stop
                stop_price = current_price * (1 + stop_offset_percent / 100)
                limit_price = stop_price * (1 - limit_offset_percent / 100)
            else:
                # For sell orders: stop price below current, limit price above stop
                stop_price = current_price * (1 - stop_offset_percent / 100)
                limit_price = stop_price * (1 + limit_offset_percent / 100)
            
            return stop_price, limit_price
            
        except Exception as e:
            logger.error(f"Error calculating stop-limit prices: {e}")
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