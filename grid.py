import time
import math
from typing import Dict, Any, List, Optional, Tuple
import logging
from datetime import datetime
from ..client import BinanceFuturesClient
from ..utils import (
    validate_symbol, validate_quantity, validate_price, validate_side,
    log_order_action, ValidationError
)

logger = logging.getLogger('BinanceBot')

class GridOrders:
    """Grid Orders implementation for Binance Futures - Automated buy-low/sell-high strategy"""
    
    def __init__(self, client: BinanceFuturesClient):
        """Initialize GridOrders with Binance client"""
        self.client = client
        self.active_grids = {}  # Track active grid strategies
        logger.info("GridOrders module initialized")
    
    def create_grid_strategy(self, symbol: str, side: str, total_quantity: float,
                           upper_price: float, lower_price: float, num_grids: int,
                           grid_type: str = 'ARITHMETIC') -> Dict[str, Any]:
        """
        Create a grid trading strategy
        
        Args:
            symbol: Trading symbol (e.g., 'BTCUSDT')
            side: 'BUY' or 'SELL' (initial direction)
            total_quantity: Total quantity to trade
            upper_price: Upper price boundary
            lower_price: Lower price boundary
            num_grids: Number of grid levels
            grid_type: 'ARITHMETIC' or 'GEOMETRIC'
            
        Returns:
            Grid strategy configuration
        """
        try:
            # Validate inputs
            validate_symbol(symbol)
            validate_side(side)
            validate_quantity(total_quantity)
            validate_price(upper_price)
            validate_price(lower_price)
            
            if upper_price <= lower_price:
                raise ValidationError("Upper price must be greater than lower price")
            
            if num_grids < 2 or num_grids > 100:
                raise ValidationError("Number of grids must be between 2 and 100")
            
            if grid_type not in ['ARITHMETIC', 'GEOMETRIC']:
                raise ValidationError("Grid type must be 'ARITHMETIC' or 'GEOMETRIC'")
            
            # Calculate grid levels
            if grid_type == 'ARITHMETIC':
                grid_levels = self._calculate_arithmetic_grids(lower_price, upper_price, num_grids)
            else:
                grid_levels = self._calculate_geometric_grids(lower_price, upper_price, num_grids)
            
            # Calculate quantity per grid
            quantity_per_grid = total_quantity / (num_grids - 1)
            
            # Generate unique grid ID
            grid_id = f"GRID_{symbol}_{side}_{int(time.time())}"
            
            # Create grid strategy configuration
            grid_config = {
                'grid_id': grid_id,
                'symbol': symbol,
                'side': side.upper(),
                'total_quantity': total_quantity,
                'quantity_per_grid': quantity_per_grid,
                'upper_price': upper_price,
                'lower_price': lower_price,
                'num_grids': num_grids,
                'grid_type': grid_type,
                'grid_levels': grid_levels,
                'created_time': datetime.now(),
                'status': 'CONFIGURED',
                'orders': [],
                'trades': [],
                'total_profit': 0,
                'total_trades': 0
            }
            
            logger.info(f"Grid strategy created: {grid_id} - {symbol} {side} "
                       f"({lower_price} - {upper_price}) with {num_grids} grids")
            
            return grid_config
            
        except ValidationError as e:
            logger.error(f"Validation error in grid strategy: {e}")
            raise
        except Exception as e:
            logger.error(f"Error creating grid strategy: {e}")
            raise
    
    def _calculate_arithmetic_grids(self, lower_price: float, upper_price: float, 
                                   num_grids: int) -> List[float]:
        """Calculate arithmetic grid levels"""
        price_range = upper_price - lower_price
        grid_spacing = price_range / (num_grids - 1)
        
        grid_levels = []
        for i in range(num_grids):
            price = lower_price + (i * grid_spacing)
            grid_levels.append(round(price, 8))
        
        return grid_levels
    
    def _calculate_geometric_grids(self, lower_price: float, upper_price: float, 
                                  num_grids: int) -> List[float]:
        """Calculate geometric grid levels"""
        ratio = (upper_price / lower_price) ** (1 / (num_grids - 1))
        
        grid_levels = []
        for i in range(num_grids):
            price = lower_price * (ratio ** i)
            grid_levels.append(round(price, 8))
        
        return grid_levels
    
    def execute_grid_strategy(self, grid_config: Dict[str, Any], 
                            auto_rebalance: bool = True) -> Dict[str, Any]:
        """
        Execute a grid trading strategy
        
        Args:
            grid_config: Grid strategy configuration
            auto_rebalance: Whether to automatically rebalance the grid
            
        Returns:
            Grid execution summary
        """
        try:
            grid_id = grid_config['grid_id']
            symbol = grid_config['symbol']
            side = grid_config['side']
            grid_levels = grid_config['grid_levels']
            quantity_per_grid = grid_config['quantity_per_grid']
            
            # Get current market price
            current_price = self.client.get_mark_price(symbol)
            
            logger.info(f"Executing grid strategy: {grid_id} at current price {current_price}")
            
            # Initialize grid execution
            grid_config['status'] = 'RUNNING'
            grid_config['start_time'] = datetime.now()
            grid_config['current_price'] = current_price
            
            # Store active grid
            self.active_grids[grid_id] = grid_config
            
            # Place initial orders based on current price
            placed_orders = []
            
            for i, grid_price in enumerate(grid_levels):
                try:
                    if grid_price < current_price:
                        # Place buy order below current price
                        order_side = 'BUY'
                    else:
                        # Place sell order above current price
                        order_side = 'SELL'
                    
                    # Place limit order
                    order_result = self.client.place_limit_order(
                        symbol=symbol,
                        side=order_side,
                        quantity=quantity_per_grid,
                        price=grid_price,
                        time_in_force='GTC'
                    )
                    
                    # Record order
                    order_info = {
                        'order_id': order_result['orderId'],
                        'grid_level': i,
                        'price': grid_price,
                        'side': order_side,
                        'quantity': quantity_per_grid,
                        'status': 'NEW',
                        'placed_time': datetime.now(),
                        'result': order_result
                    }
                    
                    placed_orders.append(order_info)
                    grid_config['orders'].append(order_info)
                    
                    logger.info(f"Grid order placed: {order_side} {quantity_per_grid} @ {grid_price}")
                    
                except Exception as e:
                    logger.error(f"Error placing grid order at level {i}: {e}")
            
            grid_config['placed_orders'] = placed_orders
            
            logger.info(f"Grid strategy execution started: {grid_id} with {len(placed_orders)} orders")
            return grid_config
            
        except Exception as e:
            logger.error(f"Error executing grid strategy: {e}")
            raise
    
    def execute_martingale_grid(self, symbol: str, side: str, base_quantity: float,
                               upper_price: float, lower_price: float, num_grids: int,
                               multiplier: float = 2.0) -> Dict[str, Any]:
        """
        Execute a Martingale grid strategy (increasing position sizes)
        
        Args:
            symbol: Trading symbol (e.g., 'BTCUSDT')
            side: 'BUY' or 'SELL'
            base_quantity: Base quantity for first grid
            upper_price: Upper price boundary
            lower_price: Lower price boundary
            num_grids: Number of grid levels
            multiplier: Quantity multiplier for each grid level
            
        Returns:
            Martingale grid execution summary
        """
        try:
            # Validate inputs
            validate_symbol(symbol)
            validate_side(side)
            validate_quantity(base_quantity)
            validate_price(upper_price)
            validate_price(lower_price)
            
            if multiplier <= 1.0:
                raise ValidationError("Multiplier must be greater than 1.0")
            
            # Calculate grid levels
            grid_levels = self._calculate_arithmetic_grids(lower_price, upper_price, num_grids)
            
            # Calculate quantities for each grid level
            quantities = []
            total_quantity = 0
            for i in range(num_grids):
                quantity = base_quantity * (multiplier ** i)
                quantities.append(quantity)
                total_quantity += quantity
            
            # Generate unique grid ID
            grid_id = f"MARTINGALE_GRID_{symbol}_{side}_{int(time.time())}"
            
            # Create grid configuration
            grid_config = {
                'grid_id': grid_id,
                'symbol': symbol,
                'side': side.upper(),
                'base_quantity': base_quantity,
                'total_quantity': total_quantity,
                'multiplier': multiplier,
                'upper_price': upper_price,
                'lower_price': lower_price,
                'num_grids': num_grids,
                'grid_type': 'MARTINGALE',
                'grid_levels': grid_levels,
                'quantities': quantities,
                'created_time': datetime.now(),
                'status': 'CONFIGURED',
                'orders': [],
                'trades': []
            }
            
            logger.info(f"Martingale grid strategy created: {grid_id} - {symbol} {side}")
            
            # Execute the grid
            return self.execute_grid_strategy(grid_config)
            
        except Exception as e:
            logger.error(f"Error executing Martingale grid: {e}")
            raise
    
    def execute_dca_grid(self, symbol: str, side: str, total_investment: float,
                        upper_price: float, lower_price: float, num_grids: int) -> Dict[str, Any]:
        """
        Execute a Dollar-Cost Averaging (DCA) grid strategy
        
        Args:
            symbol: Trading symbol (e.g., 'BTCUSDT')
            side: 'BUY' or 'SELL'
            total_investment: Total investment amount in USDT
            upper_price: Upper price boundary
            lower_price: Lower price boundary
            num_grids: Number of grid levels
            
        Returns:
            DCA grid execution summary
        """
        try:
            # Validate inputs
            validate_symbol(symbol)
            validate_side(side)
            
            if total_investment <= 0:
                raise ValidationError("Total investment must be greater than 0")
            
            validate_price(upper_price)
            validate_price(lower_price)
            
            # Calculate grid levels
            grid_levels = self._calculate_arithmetic_grids(lower_price, upper_price, num_grids)
            
            # Calculate investment per grid
            investment_per_grid = total_investment / num_grids
            
            # Calculate quantities for each grid level
            quantities = []
            for price in grid_levels:
                quantity = investment_per_grid / price
                quantities.append(quantity)
            
            # Generate unique grid ID
            grid_id = f"DCA_GRID_{symbol}_{side}_{int(time.time())}"
            
            # Create grid configuration
            grid_config = {
                'grid_id': grid_id,
                'symbol': symbol,
                'side': side.upper(),
                'total_investment': total_investment,
                'investment_per_grid': investment_per_grid,
                'upper_price': upper_price,
                'lower_price': lower_price,
                'num_grids': num_grids,
                'grid_type': 'DCA',
                'grid_levels': grid_levels,
                'quantities': quantities,
                'created_time': datetime.now(),
                'status': 'CONFIGURED',
                'orders': [],
                'trades': []
            }
            
            logger.info(f"DCA grid strategy created: {grid_id} - {symbol} {side}")
            
            # Execute the grid
            return self.execute_grid_strategy(grid_config)
            
        except Exception as e:
            logger.error(f"Error executing DCA grid: {e}")
            raise
    
    def monitor_grid_orders(self, grid_id: str) -> Dict[str, Any]:
        """
        Monitor and update grid orders status
        
        Args:
            grid_id: Grid strategy ID
            
        Returns:
            Updated grid status
        """
        try:
            if grid_id not in self.active_grids:
                raise ValidationError(f"Grid {grid_id} not found")
            
            grid_config = self.active_grids[grid_id]
            symbol = grid_config['symbol']
            
            # Update order statuses
            updated_orders = []
            filled_orders = []
            
            for order_info in grid_config['orders']:
                try:
                    order_status = self.client.get_order_status(symbol, order_info['order_id'])
                    
                    # Update order info
                    order_info['status'] = order_status['status']
                    order_info['filled_quantity'] = float(order_status.get('executedQty', 0))
                    order_info['avg_price'] = float(order_status.get('avgPrice', 0))
                    
                    updated_orders.append(order_info)
                    
                    # Check if order was filled
                    if order_status['status'] == 'FILLED':
                        filled_orders.append(order_info)
                        
                        # Record trade
                        trade_info = {
                            'order_id': order_info['order_id'],
                            'grid_level': order_info['grid_level'],
                            'price': order_info['price'],
                            'side': order_info['side'],
                            'quantity': order_info['filled_quantity'],
                            'avg_price': order_info['avg_price'],
                            'timestamp': datetime.now()
                        }
                        grid_config['trades'].append(trade_info)
                        
                        logger.info(f"Grid order filled: {order_info['order_id']} "
                                   f"({order_info['side']} {order_info['filled_quantity']} @ {order_info['avg_price']})")
                        
                except Exception as e:
                    logger.warning(f"Error updating order status: {e}")
                    updated_orders.append(order_info)
            
            # Update grid configuration
            grid_config['orders'] = updated_orders
            grid_config['total_trades'] = len(grid_config['trades'])
            
            # Calculate profit/loss
            if grid_config['trades']:
                total_profit = self._calculate_grid_profit(grid_config)
                grid_config['total_profit'] = total_profit
            
            return grid_config
            
        except Exception as e:
            logger.error(f"Error monitoring grid orders: {e}")
            raise
    
    def _calculate_grid_profit(self, grid_config: Dict[str, Any]) -> float:
        """Calculate total profit/loss for grid strategy"""
        try:
            total_profit = 0
            
            for trade in grid_config['trades']:
                if trade['side'] == 'BUY':
                    # For buy trades, profit is negative (cost)
                    total_profit -= trade['quantity'] * trade['avg_price']
                else:
                    # For sell trades, profit is positive (revenue)
                    total_profit += trade['quantity'] * trade['avg_price']
            
            return total_profit
            
        except Exception as e:
            logger.error(f"Error calculating grid profit: {e}")
            return 0
    
    def stop_grid_strategy(self, grid_id: str) -> Dict[str, Any]:
        """
        Stop a grid trading strategy
        
        Args:
            grid_id: Grid strategy ID
            
        Returns:
            Grid stop summary
        """
        try:
            if grid_id not in self.active_grids:
                raise ValidationError(f"Grid {grid_id} not found")
            
            grid_config = self.active_grids[grid_id]
            symbol = grid_config['symbol']
            
            # Cancel all open orders
            cancelled_orders = []
            for order_info in grid_config['orders']:
                try:
                    if order_info['status'] == 'NEW':
                        cancel_result = self.client.cancel_order(symbol, order_info['order_id'])
                        cancelled_orders.append({
                            'order_id': order_info['order_id'],
                            'cancel_result': cancel_result
                        })
                        order_info['status'] = 'CANCELLED'
                        logger.info(f"Cancelled grid order: {order_info['order_id']}")
                except Exception as e:
                    logger.warning(f"Error cancelling order {order_info['order_id']}: {e}")
            
            # Update grid status
            grid_config['status'] = 'STOPPED'
            grid_config['stop_time'] = datetime.now()
            grid_config['cancelled_orders'] = cancelled_orders
            
            # Remove from active grids
            del self.active_grids[grid_id]
            
            logger.info(f"Grid strategy stopped: {grid_id}")
            return grid_config
            
        except Exception as e:
            logger.error(f"Error stopping grid strategy: {e}")
            raise
    
    def get_grid_status(self, grid_id: str) -> Optional[Dict[str, Any]]:
        """
        Get status of a specific grid strategy
        
        Args:
            grid_id: Grid strategy ID
            
        Returns:
            Grid status information
        """
        try:
            if grid_id not in self.active_grids:
                return None
            
            return self.active_grids[grid_id]
            
        except Exception as e:
            logger.error(f"Error getting grid status: {e}")
            raise
    
    def get_all_active_grids(self) -> List[Dict[str, Any]]:
        """
        Get all active grid strategies
        
        Returns:
            List of all active grid strategies
        """
        try:
            return list(self.active_grids.values())
        except Exception as e:
            logger.error(f"Error getting all active grids: {e}")
            raise 