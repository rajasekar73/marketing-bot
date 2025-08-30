from typing import Dict, Any, Optional
import logging
from .client import BinanceFuturesClient
from .utils import (
    validate_symbol, validate_quantity, validate_price, validate_side,
    validate_time_in_force, log_order_action, ValidationError, format_quantity, format_price
)

logger = logging.getLogger('BinanceBot')

class LimitOrders:
    """Limit Orders implementation for Binance Futures"""
    
    def __init__(self, client: BinanceFuturesClient):
        """Initialize LimitOrders with Binance client"""
        self.client = client
        logger.info("LimitOrders module initialized")
    
    def place_limit_buy(self, symbol: str, quantity: float, price: float,
                       time_in_force: str = 'GTC', reduce_only: bool = False) -> Dict[str, Any]:
        """
        Place a limit buy order
        
        Args:
            symbol: Trading symbol (e.g., 'BTCUSDT')
            quantity: Order quantity
            price: Limit price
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
            validate_time_in_force(time_in_force)
            
            logger.info(f"Placing limit buy order: {symbol} - {quantity} @ {price}")
            
            # Place the order
            result = self.client.place_limit_order(
                symbol=symbol,
                side='BUY',
                quantity=quantity,
                price=price,
                time_in_force=time_in_force,
                reduce_only=reduce_only
            )
            
            logger.info(f"Limit buy order placed successfully: {result['orderId']}")
            return result
            
        except ValidationError as e:
            logger.error(f"Validation error in limit buy: {e}")
            raise
        except Exception as e:
            logger.error(f"Error placing limit buy order: {e}")
            raise
    
    def place_limit_sell(self, symbol: str, quantity: float, price: float,
                        time_in_force: str = 'GTC', reduce_only: bool = False) -> Dict[str, Any]:
        """
        Place a limit sell order
        
        Args:
            symbol: Trading symbol (e.g., 'BTCUSDT')
            quantity: Order quantity
            price: Limit price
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
            validate_time_in_force(time_in_force)
            
            logger.info(f"Placing limit sell order: {symbol} - {quantity} @ {price}")
            
            # Place the order
            result = self.client.place_limit_order(
                symbol=symbol,
                side='SELL',
                quantity=quantity,
                price=price,
                time_in_force=time_in_force,
                reduce_only=reduce_only
            )
            
            logger.info(f"Limit sell order placed successfully: {result['orderId']}")
            return result
            
        except ValidationError as e:
            logger.error(f"Validation error in limit sell: {e}")
            raise
        except Exception as e:
            logger.error(f"Error placing limit sell order: {e}")
            raise
    
    def place_limit_order_by_value(self, symbol: str, side: str, notional_value: float,
                                  price: float, time_in_force: str = 'GTC') -> Dict[str, Any]:
        """
        Place a limit order by notional value (USDT amount)
        
        Args:
            symbol: Trading symbol (e.g., 'BTCUSDT')
            side: 'BUY' or 'SELL'
            notional_value: Order value in USDT
            price: Limit price
            time_in_force: Time in force (GTC, IOC, FOK, GTX)
            
        Returns:
            Order response from Binance
        """
        try:
            # Validate inputs
            validate_symbol(symbol)
            validate_side(side)
            validate_price(price)
            validate_time_in_force(time_in_force)
            
            if notional_value <= 0:
                raise ValidationError("Notional value must be greater than 0")
            
            # Calculate quantity based on notional value and price
            quantity = notional_value / price
            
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
            
            logger.info(f"Placing limit order by value: {symbol} {side} - {notional_value} USDT @ {price}")
            
            # Place the order
            result = self.client.place_limit_order(
                symbol=symbol,
                side=side.upper(),
                quantity=quantity,
                price=price,
                time_in_force=time_in_force
            )
            
            logger.info(f"Limit order by value placed successfully: {result['orderId']}")
            return result
            
        except ValidationError as e:
            logger.error(f"Validation error in limit order by value: {e}")
            raise
        except Exception as e:
            logger.error(f"Error placing limit order by value: {e}")
            raise
    
    def place_buy_below_market(self, symbol: str, quantity: float, 
                              price_offset_percent: float = 1.0) -> Dict[str, Any]:
        """
        Place a limit buy order below current market price
        
        Args:
            symbol: Trading symbol (e.g., 'BTCUSDT')
            quantity: Order quantity
            price_offset_percent: Percentage below market price (default 1%)
            
        Returns:
            Order response from Binance
        """
        try:
            # Validate inputs
            validate_symbol(symbol)
            validate_quantity(quantity)
            
            if price_offset_percent <= 0:
                raise ValidationError("Price offset percentage must be greater than 0")
            
            # Get current market price
            current_price = self.client.get_mark_price(symbol)
            
            # Calculate limit price
            limit_price = current_price * (1 - price_offset_percent / 100)
            
            logger.info(f"Placing buy below market: {symbol} - {quantity} @ {limit_price} "
                       f"(current: {current_price}, offset: {price_offset_percent}%)")
            
            # Place the order
            result = self.place_limit_buy(symbol, quantity, limit_price)
            
            return result
            
        except ValidationError as e:
            logger.error(f"Validation error in buy below market: {e}")
            raise
        except Exception as e:
            logger.error(f"Error placing buy below market order: {e}")
            raise
    
    def place_sell_above_market(self, symbol: str, quantity: float,
                               price_offset_percent: float = 1.0) -> Dict[str, Any]:
        """
        Place a limit sell order above current market price
        
        Args:
            symbol: Trading symbol (e.g., 'BTCUSDT')
            quantity: Order quantity
            price_offset_percent: Percentage above market price (default 1%)
            
        Returns:
            Order response from Binance
        """
        try:
            # Validate inputs
            validate_symbol(symbol)
            validate_quantity(quantity)
            
            if price_offset_percent <= 0:
                raise ValidationError("Price offset percentage must be greater than 0")
            
            # Get current market price
            current_price = self.client.get_mark_price(symbol)
            
            # Calculate limit price
            limit_price = current_price * (1 + price_offset_percent / 100)
            
            logger.info(f"Placing sell above market: {symbol} - {quantity} @ {limit_price} "
                       f"(current: {current_price}, offset: {price_offset_percent}%)")
            
            # Place the order
            result = self.place_limit_sell(symbol, quantity, limit_price)
            
            return result
            
        except ValidationError as e:
            logger.error(f"Validation error in sell above market: {e}")
            raise
        except Exception as e:
            logger.error(f"Error placing sell above market order: {e}")
            raise
    
    def place_take_profit_order(self, symbol: str, quantity: float, 
                               take_profit_price: float, reduce_only: bool = True) -> Dict[str, Any]:
        """
        Place a take profit limit order
        
        Args:
            symbol: Trading symbol (e.g., 'BTCUSDT')
            quantity: Order quantity
            take_profit_price: Take profit price
            reduce_only: Whether this order should only reduce position
            
        Returns:
            Order response from Binance
        """
        try:
            # Validate inputs
            validate_symbol(symbol)
            validate_quantity(quantity)
            validate_price(take_profit_price)
            
            logger.info(f"Placing take profit order: {symbol} - {quantity} @ {take_profit_price}")
            
            # Place the order
            result = self.client.place_limit_order(
                symbol=symbol,
                side='SELL',  # Take profit is typically a sell order
                quantity=quantity,
                price=take_profit_price,
                reduce_only=reduce_only
            )
            
            logger.info(f"Take profit order placed successfully: {result['orderId']}")
            return result
            
        except ValidationError as e:
            logger.error(f"Validation error in take profit order: {e}")
            raise
        except Exception as e:
            logger.error(f"Error placing take profit order: {e}")
            raise
    
    def place_stop_loss_order(self, symbol: str, quantity: float,
                             stop_loss_price: float, reduce_only: bool = True) -> Dict[str, Any]:
        """
        Place a stop loss limit order
        
        Args:
            symbol: Trading symbol (e.g., 'BTCUSDT')
            quantity: Order quantity
            stop_loss_price: Stop loss price
            reduce_only: Whether this order should only reduce position
            
        Returns:
            Order response from Binance
        """
        try:
            # Validate inputs
            validate_symbol(symbol)
            validate_quantity(quantity)
            validate_price(stop_loss_price)
            
            logger.info(f"Placing stop loss order: {symbol} - {quantity} @ {stop_loss_price}")
            
            # Place the order
            result = self.client.place_limit_order(
                symbol=symbol,
                side='SELL',  # Stop loss is typically a sell order
                quantity=quantity,
                price=stop_loss_price,
                reduce_only=reduce_only
            )
            
            logger.info(f"Stop loss order placed successfully: {result['orderId']}")
            return result
            
        except ValidationError as e:
            logger.error(f"Validation error in stop loss order: {e}")
            raise
        except Exception as e:
            logger.error(f"Error placing stop loss order: {e}")
            raise
    
    def modify_order(self, symbol: str, order_id: int, new_quantity: float = None,
                    new_price: float = None) -> Dict[str, Any]:
        """
        Modify an existing limit order
        
        Args:
            symbol: Trading symbol
            order_id: Order ID to modify
            new_quantity: New quantity (optional)
            new_price: New price (optional)
            
        Returns:
            Modified order response
        """
        try:
            # Validate inputs
            validate_symbol(symbol)
            
            if new_quantity is not None:
                validate_quantity(new_quantity)
            if new_price is not None:
                validate_price(new_price)
            
            # First cancel the existing order
            self.client.cancel_order(symbol, order_id)
            
            # Get the original order details
            original_order = self.client.get_order_status(symbol, order_id)
            
            # Use new values or original values
            quantity = new_quantity if new_quantity is not None else float(original_order['origQty'])
            price = new_price if new_price is not None else float(original_order['price'])
            side = original_order['side']
            
            logger.info(f"Modifying order {order_id}: {symbol} {side} - {quantity} @ {price}")
            
            # Place new order with modified parameters
            result = self.client.place_limit_order(
                symbol=symbol,
                side=side,
                quantity=quantity,
                price=price,
                time_in_force=original_order.get('timeInForce', 'GTC'),
                reduce_only=original_order.get('reduceOnly', False)
            )
            
            logger.info(f"Order modified successfully: {result['orderId']}")
            return result
            
        except Exception as e:
            logger.error(f"Error modifying order: {e}")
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