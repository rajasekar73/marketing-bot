import time
import math
from typing import Dict, Any, List, Optional
import logging
from datetime import datetime, timedelta
from ..client import BinanceFuturesClient
from ..utils import (
    validate_symbol, validate_quantity, validate_price, validate_side,
    log_order_action, ValidationError
)

logger = logging.getLogger('BinanceBot')

class TWAPOrders:
    """TWAP (Time-Weighted Average Price) Orders implementation for Binance Futures"""
    
    def __init__(self, client: BinanceFuturesClient):
        """Initialize TWAPOrders with Binance client"""
        self.client = client
        self.active_twap_orders = {}  # Track active TWAP orders
        logger.info("TWAPOrders module initialized")
    
    def execute_twap_strategy(self, symbol: str, side: str, total_quantity: float,
                             duration_minutes: int, num_chunks: int = 10,
                             price_limit: float = None, time_in_force: str = 'GTC') -> Dict[str, Any]:
        """
        Execute a TWAP strategy by splitting a large order into smaller chunks over time
        
        Args:
            symbol: Trading symbol (e.g., 'BTCUSDT')
            side: 'BUY' or 'SELL'
            total_quantity: Total quantity to trade
            duration_minutes: Total duration in minutes
            num_chunks: Number of chunks to split the order into
            price_limit: Optional price limit for limit orders
            time_in_force: Time in force for limit orders
            
        Returns:
            TWAP strategy execution summary
        """
        try:
            # Validate inputs
            validate_symbol(symbol)
            validate_side(side)
            validate_quantity(total_quantity)
            
            if duration_minutes <= 0:
                raise ValidationError("Duration must be greater than 0")
            
            if num_chunks <= 0 or num_chunks > 100:
                raise ValidationError("Number of chunks must be between 1 and 100")
            
            if price_limit is not None:
                validate_price(price_limit)
            
            # Calculate chunk size and interval
            chunk_quantity = total_quantity / num_chunks
            interval_seconds = (duration_minutes * 60) / num_chunks
            
            logger.info(f"Starting TWAP strategy: {symbol} {side} - {total_quantity} "
                       f"over {duration_minutes} minutes in {num_chunks} chunks")
            
            # Generate unique TWAP ID
            twap_id = f"TWAP_{symbol}_{side}_{int(time.time())}"
            
            # Initialize TWAP tracking
            twap_summary = {
                'twap_id': twap_id,
                'symbol': symbol,
                'side': side.upper(),
                'total_quantity': total_quantity,
                'chunk_quantity': chunk_quantity,
                'num_chunks': num_chunks,
                'duration_minutes': duration_minutes,
                'interval_seconds': interval_seconds,
                'start_time': datetime.now(),
                'orders_placed': [],
                'orders_filled': [],
                'orders_cancelled': [],
                'total_filled': 0,
                'total_cost': 0,
                'status': 'RUNNING'
            }
            
            # Store TWAP order
            self.active_twap_orders[twap_id] = twap_summary
            
            # Execute chunks
            for chunk_num in range(num_chunks):
                try:
                    # Calculate delay for this chunk
                    delay = chunk_num * interval_seconds
                    
                    # Place order for this chunk
                    if price_limit is not None:
                        # Use limit order
                        order_result = self._place_twap_limit_order(
                            symbol, side, chunk_quantity, price_limit, time_in_force, twap_id, chunk_num
                        )
                    else:
                        # Use market order
                        order_result = self._place_twap_market_order(
                            symbol, side, chunk_quantity, twap_id, chunk_num
                        )
                    
                    # Record order
                    twap_summary['orders_placed'].append({
                        'chunk_num': chunk_num,
                        'order_id': order_result.get('orderId'),
                        'quantity': chunk_quantity,
                        'timestamp': datetime.now(),
                        'result': order_result
                    })
                    
                    logger.info(f"TWAP chunk {chunk_num + 1}/{num_chunks} placed: {order_result.get('orderId')}")
                    
                    # Wait for next chunk (except for the last one)
                    if chunk_num < num_chunks - 1:
                        time.sleep(interval_seconds)
                        
                except Exception as e:
                    logger.error(f"Error placing TWAP chunk {chunk_num}: {e}")
                    twap_summary['orders_cancelled'].append({
                        'chunk_num': chunk_num,
                        'error': str(e),
                        'timestamp': datetime.now()
                    })
            
            # Mark TWAP as completed
            twap_summary['status'] = 'COMPLETED'
            twap_summary['end_time'] = datetime.now()
            
            logger.info(f"TWAP strategy completed: {twap_id}")
            return twap_summary
            
        except ValidationError as e:
            logger.error(f"Validation error in TWAP strategy: {e}")
            raise
        except Exception as e:
            logger.error(f"Error executing TWAP strategy: {e}")
            raise
    
    def _place_twap_market_order(self, symbol: str, side: str, quantity: float,
                                twap_id: str, chunk_num: int) -> Dict[str, Any]:
        """Place a market order for TWAP chunk"""
        try:
            order_result = self.client.place_market_order(
                symbol=symbol,
                side=side.upper(),
                quantity=quantity
            )
            
            # Update TWAP summary
            if twap_id in self.active_twap_orders:
                self.active_twap_orders[twap_id]['total_filled'] += quantity
                self.active_twap_orders[twap_id]['orders_filled'].append({
                    'chunk_num': chunk_num,
                    'order_id': order_result.get('orderId'),
                    'quantity': quantity,
                    'price': float(order_result.get('avgPrice', 0)),
                    'timestamp': datetime.now()
                })
            
            return order_result
            
        except Exception as e:
            logger.error(f"Error placing TWAP market order: {e}")
            raise
    
    def _place_twap_limit_order(self, symbol: str, side: str, quantity: float,
                               price: float, time_in_force: str, twap_id: str, chunk_num: int) -> Dict[str, Any]:
        """Place a limit order for TWAP chunk"""
        try:
            order_result = self.client.place_limit_order(
                symbol=symbol,
                side=side.upper(),
                quantity=quantity,
                price=price,
                time_in_force=time_in_force
            )
            
            return order_result
            
        except Exception as e:
            logger.error(f"Error placing TWAP limit order: {e}")
            raise
    
    def execute_adaptive_twap(self, symbol: str, side: str, total_quantity: float,
                             duration_minutes: int, volatility_threshold: float = 0.02,
                             price_limit: float = None) -> Dict[str, Any]:
        """
        Execute an adaptive TWAP strategy that adjusts chunk sizes based on market volatility
        
        Args:
            symbol: Trading symbol (e.g., 'BTCUSDT')
            side: 'BUY' or 'SELL'
            total_quantity: Total quantity to trade
            duration_minutes: Total duration in minutes
            volatility_threshold: Volatility threshold for adaptive sizing
            price_limit: Optional price limit for limit orders
            
        Returns:
            Adaptive TWAP strategy execution summary
        """
        try:
            # Validate inputs
            validate_symbol(symbol)
            validate_side(side)
            validate_quantity(total_quantity)
            
            if duration_minutes <= 0:
                raise ValidationError("Duration must be greater than 0")
            
            if volatility_threshold <= 0:
                raise ValidationError("Volatility threshold must be greater than 0")
            
            logger.info(f"Starting adaptive TWAP strategy: {symbol} {side} - {total_quantity}")
            
            # Get initial market data
            initial_price = self.client.get_mark_price(symbol)
            
            # Calculate base chunk size and interval
            base_chunk_size = total_quantity / 10  # Start with 10 chunks
            interval_seconds = (duration_minutes * 60) / 10
            
            # Generate unique TWAP ID
            twap_id = f"ADAPTIVE_TWAP_{symbol}_{side}_{int(time.time())}"
            
            # Initialize adaptive TWAP tracking
            twap_summary = {
                'twap_id': twap_id,
                'symbol': symbol,
                'side': side.upper(),
                'total_quantity': total_quantity,
                'duration_minutes': duration_minutes,
                'volatility_threshold': volatility_threshold,
                'initial_price': initial_price,
                'start_time': datetime.now(),
                'orders_placed': [],
                'total_filled': 0,
                'status': 'RUNNING'
            }
            
            # Store TWAP order
            self.active_twap_orders[twap_id] = twap_summary
            
            remaining_quantity = total_quantity
            chunk_num = 0
            
            while remaining_quantity > 0:
                try:
                    # Get current market price
                    current_price = self.client.get_mark_price(symbol)
                    
                    # Calculate price volatility
                    price_change = abs(current_price - initial_price) / initial_price
                    
                    # Adjust chunk size based on volatility
                    if price_change > volatility_threshold:
                        # High volatility: use smaller chunks
                        chunk_size = min(base_chunk_size * 0.5, remaining_quantity)
                    else:
                        # Low volatility: use larger chunks
                        chunk_size = min(base_chunk_size * 1.5, remaining_quantity)
                    
                    # Place order for this chunk
                    if price_limit is not None:
                        order_result = self._place_twap_limit_order(
                            symbol, side, chunk_size, price_limit, 'GTC', twap_id, chunk_num
                        )
                    else:
                        order_result = self._place_twap_market_order(
                            symbol, side, chunk_size, twap_id, chunk_num
                        )
                    
                    # Record order
                    twap_summary['orders_placed'].append({
                        'chunk_num': chunk_num,
                        'order_id': order_result.get('orderId'),
                        'quantity': chunk_size,
                        'price': current_price,
                        'volatility': price_change,
                        'timestamp': datetime.now()
                    })
                    
                    remaining_quantity -= chunk_size
                    chunk_num += 1
                    
                    logger.info(f"Adaptive TWAP chunk {chunk_num} placed: {chunk_size} "
                               f"(volatility: {price_change:.4f})")
                    
                    # Wait for next chunk
                    if remaining_quantity > 0:
                        time.sleep(interval_seconds)
                        
                except Exception as e:
                    logger.error(f"Error placing adaptive TWAP chunk {chunk_num}: {e}")
                    break
            
            # Mark TWAP as completed
            twap_summary['status'] = 'COMPLETED'
            twap_summary['end_time'] = datetime.now()
            twap_summary['final_quantity'] = total_quantity - remaining_quantity
            
            logger.info(f"Adaptive TWAP strategy completed: {twap_id}")
            return twap_summary
            
        except ValidationError as e:
            logger.error(f"Validation error in adaptive TWAP strategy: {e}")
            raise
        except Exception as e:
            logger.error(f"Error executing adaptive TWAP strategy: {e}")
            raise
    
    def get_twap_status(self, twap_id: str) -> Optional[Dict[str, Any]]:
        """
        Get status of a specific TWAP order
        
        Args:
            twap_id: TWAP order ID
            
        Returns:
            TWAP order status information
        """
        try:
            if twap_id not in self.active_twap_orders:
                logger.warning(f"TWAP order {twap_id} not found")
                return None
            
            twap_summary = self.active_twap_orders[twap_id]
            
            # Calculate additional metrics
            if twap_summary['orders_filled']:
                total_cost = sum(order['quantity'] * order['price'] for order in twap_summary['orders_filled'])
                avg_price = total_cost / twap_summary['total_filled']
                twap_summary['average_price'] = avg_price
                twap_summary['total_cost'] = total_cost
            
            return twap_summary
            
        except Exception as e:
            logger.error(f"Error getting TWAP status: {e}")
            raise
    
    def cancel_twap_strategy(self, twap_id: str) -> Dict[str, Any]:
        """
        Cancel an active TWAP strategy
        
        Args:
            twap_id: TWAP order ID
            
        Returns:
            Cancellation summary
        """
        try:
            if twap_id not in self.active_twap_orders:
                raise ValidationError(f"TWAP order {twap_id} not found")
            
            twap_summary = self.active_twap_orders[twap_id]
            
            # Cancel all open orders for this TWAP
            cancelled_orders = []
            for order_info in twap_summary['orders_placed']:
                try:
                    order_id = order_info['order_id']
                    if order_id:
                        # Check if order is still open
                        order_status = self.client.get_order_status(twap_summary['symbol'], order_id)
                        if order_status['status'] == 'NEW':
                            # Cancel the order
                            cancel_result = self.client.cancel_order(twap_summary['symbol'], order_id)
                            cancelled_orders.append({
                                'order_id': order_id,
                                'chunk_num': order_info['chunk_num'],
                                'cancel_result': cancel_result
                            })
                            logger.info(f"Cancelled TWAP order: {order_id}")
                except Exception as e:
                    logger.warning(f"Error cancelling order {order_id}: {e}")
            
            # Update TWAP summary
            twap_summary['status'] = 'CANCELLED'
            twap_summary['end_time'] = datetime.now()
            twap_summary['cancelled_orders'] = cancelled_orders
            
            logger.info(f"TWAP strategy cancelled: {twap_id}")
            return twap_summary
            
        except Exception as e:
            logger.error(f"Error cancelling TWAP strategy: {e}")
            raise
    
    def get_all_twap_orders(self) -> List[Dict[str, Any]]:
        """
        Get all active TWAP orders
        
        Returns:
            List of all TWAP orders
        """
        try:
            return list(self.active_twap_orders.values())
        except Exception as e:
            logger.error(f"Error getting all TWAP orders: {e}")
            raise
    
    def calculate_twap_metrics(self, twap_id: str) -> Dict[str, Any]:
        """
        Calculate detailed metrics for a TWAP order
        
        Args:
            twap_id: TWAP order ID
            
        Returns:
            TWAP metrics
        """
        try:
            twap_summary = self.get_twap_status(twap_id)
            if not twap_summary:
                return {}
            
            metrics = {
                'twap_id': twap_id,
                'completion_rate': (twap_summary['total_filled'] / twap_summary['total_quantity']) * 100,
                'total_orders': len(twap_summary['orders_placed']),
                'filled_orders': len(twap_summary['orders_filled']),
                'cancelled_orders': len(twap_summary.get('cancelled_orders', [])),
                'duration': (twap_summary['end_time'] - twap_summary['start_time']).total_seconds() / 60
            }
            
            if twap_summary['orders_filled']:
                prices = [order['price'] for order in twap_summary['orders_filled']]
                metrics['min_price'] = min(prices)
                metrics['max_price'] = max(prices)
                metrics['price_range'] = max(prices) - min(prices)
                metrics['price_volatility'] = metrics['price_range'] / metrics['min_price']
            
            return metrics
            
        except Exception as e:
            logger.error(f"Error calculating TWAP metrics: {e}")
            raise 