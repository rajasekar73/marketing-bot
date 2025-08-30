from typing import Dict, Any, Optional, List
import logging
from ..client import BinanceFuturesClient
from ..utils import (
    validate_symbol, validate_quantity, validate_price, validate_side,
    log_order_action, ValidationError
)

logger = logging.getLogger('BinanceBot')

class OCOOrders:
    """OCO (One-Cancels-the-Other) Orders implementation for Binance Futures"""
    
    def __init__(self, client: BinanceFuturesClient):
        """Initialize OCOOrders with Binance client"""
        self.client = client
        logger.info("OCOOrders module initialized")
    
    def place_oco_order(self, symbol: str, quantity: float, price: float,
                       stop_price: float, stop_limit_price: float,
                       stop_limit_time_in_force: str = 'GTC',
                       list_client_order_id: str = None,
                       limit_client_order_id: str = None,
                       stop_client_order_id: str = None,
                       limit_iceberg_qty: float = None,
                       stop_iceberg_qty: float = None,
                       new_order_resp_type: str = 'RESULT') -> Dict[str, Any]:
        """
        Place an OCO (One-Cancels-the-Other) order
        
        Args:
            symbol: Trading symbol (e.g., 'BTCUSDT')
            quantity: Order quantity
            price: Limit order price (take profit)
            stop_price: Stop order price (stop loss)
            stop_limit_price: Stop limit order price
            stop_limit_time_in_force: Time in force for stop limit order
            list_client_order_id: Client order ID for the OCO order
            limit_client_order_id: Client order ID for the limit order
            stop_client_order_id: Client order ID for the stop order
            limit_iceberg_qty: Iceberg quantity for limit order
            stop_iceberg_qty: Iceberg quantity for stop order
            new_order_resp_type: Response type (ACK, RESULT, FULL)
            
        Returns:
            OCO order response from Binance
        """
        try:
            # Validate inputs
            validate_symbol(symbol)
            validate_quantity(quantity)
            validate_price(price)
            validate_price(stop_price)
            validate_price(stop_limit_price)
            
            # Validate price relationships
            if price <= stop_price:
                raise ValidationError("Limit price must be greater than stop price for OCO orders")
            
            if stop_limit_price >= stop_price:
                raise ValidationError("Stop limit price must be less than stop price")
            
            logger.info(f"Placing OCO order: {symbol} - {quantity} "
                       f"(limit: {price}, stop: {stop_price}, stop_limit: {stop_limit_price})")
            
            # Prepare OCO order parameters
            oco_params = {
                'symbol': symbol,
                'side': 'SELL',  # OCO is typically used for selling
                'quantity': quantity,
                'price': price,
                'stopPrice': stop_price,
                'stopLimitPrice': stop_limit_price,
                'stopLimitTimeInForce': stop_limit_time_in_force,
                'newOrderRespType': new_order_resp_type
            }
            
            # Add optional parameters
            if list_client_order_id:
                oco_params['listClientOrderId'] = list_client_order_id
            if limit_client_order_id:
                oco_params['limitClientOrderId'] = limit_client_order_id
            if stop_client_order_id:
                oco_params['stopClientOrderId'] = stop_client_order_id
            if limit_iceberg_qty:
                oco_params['limitIcebergQty'] = limit_iceberg_qty
            if stop_iceberg_qty:
                oco_params['stopIcebergQty'] = stop_iceberg_qty
            
            # Place the OCO order
            result = self.client.futures_client.futures_oco_order(**oco_params)
            
            log_order_action('placement', {
                'symbol': symbol,
                'type': 'OCO',
                'quantity': quantity,
                'price': price,
                'stopPrice': stop_price,
                'stopLimitPrice': stop_limit_price
            }, result)
            
            logger.info(f"OCO order placed successfully: {result.get('orderListId', 'N/A')}")
            return result
            
        except ValidationError as e:
            logger.error(f"Validation error in OCO order: {e}")
            raise
        except Exception as e:
            logger.error(f"Error placing OCO order: {e}")
            raise
    
    def place_take_profit_stop_loss_oco(self, symbol: str, quantity: float,
                                       take_profit_price: float, stop_loss_price: float,
                                       stop_limit_price: float = None) -> Dict[str, Any]:
        """
        Place a take-profit and stop-loss OCO order
        
        Args:
            symbol: Trading symbol (e.g., 'BTCUSDT')
            quantity: Order quantity
            take_profit_price: Take profit price
            stop_loss_price: Stop loss price
            stop_limit_price: Stop limit price (optional, defaults to stop_loss_price * 0.99)
            
        Returns:
            OCO order response from Binance
        """
        try:
            # Validate inputs
            validate_symbol(symbol)
            validate_quantity(quantity)
            validate_price(take_profit_price)
            validate_price(stop_loss_price)
            
            # Set default stop limit price if not provided
            if stop_limit_price is None:
                stop_limit_price = stop_loss_price * 0.99
            
            validate_price(stop_limit_price)
            
            # Validate price relationships
            if take_profit_price <= stop_loss_price:
                raise ValidationError("Take profit price must be greater than stop loss price")
            
            if stop_limit_price >= stop_loss_price:
                raise ValidationError("Stop limit price must be less than stop loss price")
            
            logger.info(f"Placing take-profit/stop-loss OCO: {symbol} - {quantity} "
                       f"(TP: {take_profit_price}, SL: {stop_loss_price}, SLL: {stop_limit_price})")
            
            # Place the OCO order
            result = self.place_oco_order(
                symbol=symbol,
                quantity=quantity,
                price=take_profit_price,
                stop_price=stop_loss_price,
                stop_limit_price=stop_limit_price
            )
            
            return result
            
        except ValidationError as e:
            logger.error(f"Validation error in take-profit/stop-loss OCO: {e}")
            raise
        except Exception as e:
            logger.error(f"Error placing take-profit/stop-loss OCO: {e}")
            raise
    
    def place_buy_oco_order(self, symbol: str, quantity: float, price: float,
                           stop_price: float, stop_limit_price: float) -> Dict[str, Any]:
        """
        Place a buy OCO order (for closing short positions)
        
        Args:
            symbol: Trading symbol (e.g., 'BTCUSDT')
            quantity: Order quantity
            price: Limit order price (take profit)
            stop_price: Stop order price (stop loss)
            stop_limit_price: Stop limit order price
            
        Returns:
            OCO order response from Binance
        """
        try:
            # Validate inputs
            validate_symbol(symbol)
            validate_quantity(quantity)
            validate_price(price)
            validate_price(stop_price)
            validate_price(stop_limit_price)
            
            # Validate price relationships for buy orders
            if price >= stop_price:
                raise ValidationError("Limit price must be less than stop price for buy OCO orders")
            
            if stop_limit_price <= stop_price:
                raise ValidationError("Stop limit price must be greater than stop price for buy orders")
            
            logger.info(f"Placing buy OCO order: {symbol} - {quantity} "
                       f"(limit: {price}, stop: {stop_price}, stop_limit: {stop_limit_price})")
            
            # Prepare OCO order parameters for buy side
            oco_params = {
                'symbol': symbol,
                'side': 'BUY',
                'quantity': quantity,
                'price': price,
                'stopPrice': stop_price,
                'stopLimitPrice': stop_limit_price,
                'stopLimitTimeInForce': 'GTC',
                'newOrderRespType': 'RESULT'
            }
            
            # Place the OCO order
            result = self.client.futures_client.futures_oco_order(**oco_params)
            
            log_order_action('placement', {
                'symbol': symbol,
                'type': 'OCO_BUY',
                'quantity': quantity,
                'price': price,
                'stopPrice': stop_price,
                'stopLimitPrice': stop_limit_price
            }, result)
            
            logger.info(f"Buy OCO order placed successfully: {result.get('orderListId', 'N/A')}")
            return result
            
        except ValidationError as e:
            logger.error(f"Validation error in buy OCO order: {e}")
            raise
        except Exception as e:
            logger.error(f"Error placing buy OCO order: {e}")
            raise
    
    def calculate_oco_prices(self, symbol: str, side: str, current_price: float,
                           take_profit_percent: float, stop_loss_percent: float,
                           stop_limit_offset_percent: float = 1.0) -> tuple:
        """
        Calculate OCO order prices based on current price and percentages
        
        Args:
            symbol: Trading symbol
            side: 'BUY' or 'SELL'
            current_price: Current market price
            take_profit_percent: Take profit percentage
            stop_loss_percent: Stop loss percentage
            stop_limit_offset_percent: Stop limit offset percentage
            
        Returns:
            Tuple of (take_profit_price, stop_loss_price, stop_limit_price)
        """
        try:
            validate_side(side)
            validate_price(current_price)
            
            if take_profit_percent <= 0 or stop_loss_percent <= 0:
                raise ValidationError("Percentages must be greater than 0")
            
            if side.upper() == 'SELL':
                # For sell orders: take profit above current, stop loss below current
                take_profit_price = current_price * (1 + take_profit_percent / 100)
                stop_loss_price = current_price * (1 - stop_loss_percent / 100)
                stop_limit_price = stop_loss_price * (1 - stop_limit_offset_percent / 100)
            else:
                # For buy orders: take profit below current, stop loss above current
                take_profit_price = current_price * (1 - take_profit_percent / 100)
                stop_loss_price = current_price * (1 + stop_loss_percent / 100)
                stop_limit_price = stop_loss_price * (1 + stop_limit_offset_percent / 100)
            
            return take_profit_price, stop_loss_price, stop_limit_price
            
        except Exception as e:
            logger.error(f"Error calculating OCO prices: {e}")
            raise
    
    def cancel_oco_order(self, symbol: str, order_list_id: int = None,
                        list_client_order_id: str = None) -> Dict[str, Any]:
        """
        Cancel an OCO order
        
        Args:
            symbol: Trading symbol
            order_list_id: OCO order list ID
            list_client_order_id: Client order ID for the OCO order
            
        Returns:
            Cancellation response
        """
        try:
            validate_symbol(symbol)
            
            if not order_list_id and not list_client_order_id:
                raise ValidationError("Either order_list_id or list_client_order_id must be provided")
            
            # Prepare cancellation parameters
            cancel_params = {'symbol': symbol}
            if order_list_id:
                cancel_params['orderListId'] = order_list_id
            if list_client_order_id:
                cancel_params['listClientOrderId'] = list_client_order_id
            
            # Cancel the OCO order
            result = self.client.futures_client.futures_cancel_oco_order(**cancel_params)
            
            logger.info(f"OCO order cancelled successfully: {order_list_id or list_client_order_id}")
            return result
            
        except Exception as e:
            logger.error(f"Error cancelling OCO order: {e}")
            raise
    
    def get_oco_order_status(self, symbol: str, order_list_id: int = None,
                           list_client_order_id: str = None) -> Dict[str, Any]:
        """
        Get status of an OCO order
        
        Args:
            symbol: Trading symbol
            order_list_id: OCO order list ID
            list_client_order_id: Client order ID for the OCO order
            
        Returns:
            OCO order status information
        """
        try:
            validate_symbol(symbol)
            
            if not order_list_id and not list_client_order_id:
                raise ValidationError("Either order_list_id or list_client_order_id must be provided")
            
            # Prepare query parameters
            query_params = {'symbol': symbol}
            if order_list_id:
                query_params['orderListId'] = order_list_id
            if list_client_order_id:
                query_params['listClientOrderId'] = list_client_order_id
            
            # Get OCO order status
            status = self.client.futures_client.futures_get_oco_order(**query_params)
            
            logger.info(f"OCO order status retrieved: {order_list_id or list_client_order_id}")
            return status
            
        except Exception as e:
            logger.error(f"Error getting OCO order status: {e}")
            raise
    
    def get_open_oco_orders(self, symbol: str = None) -> List[Dict[str, Any]]:
        """
        Get all open OCO orders
        
        Args:
            symbol: Optional symbol filter
            
        Returns:
            List of open OCO orders
        """
        try:
            if symbol:
                validate_symbol(symbol)
            
            # Get open OCO orders
            orders = self.client.futures_client.futures_get_open_oco_orders(symbol=symbol)
            
            logger.info(f"Retrieved {len(orders)} open OCO orders")
            return orders
            
        except Exception as e:
            logger.error(f"Error getting open OCO orders: {e}")
            raise 