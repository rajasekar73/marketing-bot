import logging
from typing import Dict, Any, Optional
from .config import Config
from .client import BinanceFuturesClient
from .market_orders import MarketOrders
from .limit_orders import LimitOrders
from .advanced.stop_limit import StopLimitOrders
from .advanced.oco import OCOOrders
from .advanced.twap import TWAPOrders
from .advanced.grid import GridOrders

logger = logging.getLogger('BinanceBot')

class BinanceFuturesBot:
    """Main Binance Futures Trading Bot with all order types"""
    
    def __init__(self, api_key: str = None, api_secret: str = None, testnet: bool = True):
        """Initialize the trading bot"""
        try:
            # Setup logging
            self.logger = Config.setup_logging()
            
            # Validate configuration
            Config.validate_config()
            
            # Initialize client
            self.client = BinanceFuturesClient(api_key, api_secret, testnet)
            
            # Initialize order modules
            self.market_orders = MarketOrders(self.client)
            self.limit_orders = LimitOrders(self.client)
            self.stop_limit_orders = StopLimitOrders(self.client)
            self.oco_orders = OCOOrders(self.client)
            self.twap_orders = TWAPOrders(self.client)
            self.grid_orders = GridOrders(self.client)
            
            # Test connection
            if not self.client.test_connection():
                raise Exception("Failed to connect to Binance API")
            
            self.logger.info("Binance Futures Bot initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize bot: {e}")
            raise
    
    def get_account_info(self) -> Dict[str, Any]:
        """Get account information"""
        try:
            return self.client.get_account_info()
        except Exception as e:
            self.logger.error(f"Error getting account info: {e}")
            raise
    
    def get_position_info(self, symbol: str = None) -> list:
        """Get position information"""
        try:
            return self.client.get_position_info(symbol)
        except Exception as e:
            self.logger.error(f"Error getting position info: {e}")
            raise
    
    def get_open_orders(self, symbol: str = None) -> list:
        """Get open orders"""
        try:
            return self.client.get_open_orders(symbol)
        except Exception as e:
            self.logger.error(f"Error getting open orders: {e}")
            raise
    
    def get_mark_price(self, symbol: str) -> float:
        """Get current mark price"""
        try:
            return self.client.get_mark_price(symbol)
        except Exception as e:
            self.logger.error(f"Error getting mark price: {e}")
            raise
    
    # Market Orders
    def place_market_buy(self, symbol: str, quantity: float, reduce_only: bool = False) -> Dict[str, Any]:
        """Place a market buy order"""
        try:
            return self.market_orders.place_market_buy(symbol, quantity, reduce_only)
        except Exception as e:
            self.logger.error(f"Error placing market buy order: {e}")
            raise
    
    def place_market_sell(self, symbol: str, quantity: float, reduce_only: bool = False) -> Dict[str, Any]:
        """Place a market sell order"""
        try:
            return self.market_orders.place_market_sell(symbol, quantity, reduce_only)
        except Exception as e:
            self.logger.error(f"Error placing market sell order: {e}")
            raise
    
    def place_market_order_by_value(self, symbol: str, side: str, notional_value: float) -> Dict[str, Any]:
        """Place a market order by notional value"""
        try:
            return self.market_orders.place_market_order_by_value(symbol, side, notional_value)
        except Exception as e:
            self.logger.error(f"Error placing market order by value: {e}")
            raise
    
    def close_position(self, symbol: str) -> Dict[str, Any]:
        """Close an existing position"""
        try:
            return self.market_orders.close_position(symbol)
        except Exception as e:
            self.logger.error(f"Error closing position: {e}")
            raise
    
    # Limit Orders
    def place_limit_buy(self, symbol: str, quantity: float, price: float,
                       time_in_force: str = 'GTC', reduce_only: bool = False) -> Dict[str, Any]:
        """Place a limit buy order"""
        try:
            return self.limit_orders.place_limit_buy(symbol, quantity, price, time_in_force, reduce_only)
        except Exception as e:
            self.logger.error(f"Error placing limit buy order: {e}")
            raise
    
    def place_limit_sell(self, symbol: str, quantity: float, price: float,
                        time_in_force: str = 'GTC', reduce_only: bool = False) -> Dict[str, Any]:
        """Place a limit sell order"""
        try:
            return self.limit_orders.place_limit_sell(symbol, quantity, price, time_in_force, reduce_only)
        except Exception as e:
            self.logger.error(f"Error placing limit sell order: {e}")
            raise
    
    def place_buy_below_market(self, symbol: str, quantity: float, price_offset_percent: float = 1.0) -> Dict[str, Any]:
        """Place a limit buy order below current market price"""
        try:
            return self.limit_orders.place_buy_below_market(symbol, quantity, price_offset_percent)
        except Exception as e:
            self.logger.error(f"Error placing buy below market order: {e}")
            raise
    
    def place_sell_above_market(self, symbol: str, quantity: float, price_offset_percent: float = 1.0) -> Dict[str, Any]:
        """Place a limit sell order above current market price"""
        try:
            return self.limit_orders.place_sell_above_market(symbol, quantity, price_offset_percent)
        except Exception as e:
            self.logger.error(f"Error placing sell above market order: {e}")
            raise
    
    # Stop-Limit Orders
    def place_stop_limit_buy(self, symbol: str, quantity: float, price: float, stop_price: float,
                           time_in_force: str = 'GTC', reduce_only: bool = False) -> Dict[str, Any]:
        """Place a stop-limit buy order"""
        try:
            return self.stop_limit_orders.place_stop_limit_buy(symbol, quantity, price, stop_price, time_in_force, reduce_only)
        except Exception as e:
            self.logger.error(f"Error placing stop-limit buy order: {e}")
            raise
    
    def place_stop_limit_sell(self, symbol: str, quantity: float, price: float, stop_price: float,
                            time_in_force: str = 'GTC', reduce_only: bool = False) -> Dict[str, Any]:
        """Place a stop-limit sell order"""
        try:
            return self.stop_limit_orders.place_stop_limit_sell(symbol, quantity, price, stop_price, time_in_force, reduce_only)
        except Exception as e:
            self.logger.error(f"Error placing stop-limit sell order: {e}")
            raise
    
    def place_stop_loss_limit(self, symbol: str, quantity: float, stop_loss_price: float,
                            limit_price: float, reduce_only: bool = True) -> Dict[str, Any]:
        """Place a stop-loss limit order"""
        try:
            return self.stop_limit_orders.place_stop_loss_limit(symbol, quantity, stop_loss_price, limit_price, reduce_only)
        except Exception as e:
            self.logger.error(f"Error placing stop-loss limit order: {e}")
            raise
    
    def place_take_profit_limit(self, symbol: str, quantity: float, take_profit_price: float,
                              limit_price: float, reduce_only: bool = True) -> Dict[str, Any]:
        """Place a take-profit limit order"""
        try:
            return self.stop_limit_orders.place_take_profit_limit(symbol, quantity, take_profit_price, limit_price, reduce_only)
        except Exception as e:
            self.logger.error(f"Error placing take-profit limit order: {e}")
            raise
    
    # OCO Orders
    def place_oco_order(self, symbol: str, quantity: float, price: float, stop_price: float,
                       stop_limit_price: float, stop_limit_time_in_force: str = 'GTC') -> Dict[str, Any]:
        """Place an OCO order"""
        try:
            return self.oco_orders.place_oco_order(symbol, quantity, price, stop_price, stop_limit_price, stop_limit_time_in_force)
        except Exception as e:
            self.logger.error(f"Error placing OCO order: {e}")
            raise
    
    def place_take_profit_stop_loss_oco(self, symbol: str, quantity: float, take_profit_price: float,
                                      stop_loss_price: float, stop_limit_price: float = None) -> Dict[str, Any]:
        """Place a take-profit and stop-loss OCO order"""
        try:
            return self.oco_orders.place_take_profit_stop_loss_oco(symbol, quantity, take_profit_price, stop_loss_price, stop_limit_price)
        except Exception as e:
            self.logger.error(f"Error placing take-profit/stop-loss OCO: {e}")
            raise
    
    # TWAP Orders
    def execute_twap_strategy(self, symbol: str, side: str, total_quantity: float,
                            duration_minutes: int, num_chunks: int = 10,
                            price_limit: float = None, time_in_force: str = 'GTC') -> Dict[str, Any]:
        """Execute a TWAP strategy"""
        try:
            return self.twap_orders.execute_twap_strategy(symbol, side, total_quantity, duration_minutes, num_chunks, price_limit, time_in_force)
        except Exception as e:
            self.logger.error(f"Error executing TWAP strategy: {e}")
            raise
    
    def execute_adaptive_twap(self, symbol: str, side: str, total_quantity: float,
                            duration_minutes: int, volatility_threshold: float = 0.02,
                            price_limit: float = None) -> Dict[str, Any]:
        """Execute an adaptive TWAP strategy"""
        try:
            return self.twap_orders.execute_adaptive_twap(symbol, side, total_quantity, duration_minutes, volatility_threshold, price_limit)
        except Exception as e:
            self.logger.error(f"Error executing adaptive TWAP strategy: {e}")
            raise
    
    # Grid Orders
    def create_grid_strategy(self, symbol: str, side: str, total_quantity: float,
                           upper_price: float, lower_price: float, num_grids: int,
                           grid_type: str = 'ARITHMETIC') -> Dict[str, Any]:
        """Create a grid trading strategy"""
        try:
            return self.grid_orders.create_grid_strategy(symbol, side, total_quantity, upper_price, lower_price, num_grids, grid_type)
        except Exception as e:
            self.logger.error(f"Error creating grid strategy: {e}")
            raise
    
    def execute_grid_strategy(self, grid_config: Dict[str, Any], auto_rebalance: bool = True) -> Dict[str, Any]:
        """Execute a grid trading strategy"""
        try:
            return self.grid_orders.execute_grid_strategy(grid_config, auto_rebalance)
        except Exception as e:
            self.logger.error(f"Error executing grid strategy: {e}")
            raise
    
    def execute_martingale_grid(self, symbol: str, side: str, base_quantity: float,
                              upper_price: float, lower_price: float, num_grids: int,
                              multiplier: float = 2.0) -> Dict[str, Any]:
        """Execute a Martingale grid strategy"""
        try:
            return self.grid_orders.execute_martingale_grid(symbol, side, base_quantity, upper_price, lower_price, num_grids, multiplier)
        except Exception as e:
            self.logger.error(f"Error executing Martingale grid: {e}")
            raise
    
    def execute_dca_grid(self, symbol: str, side: str, total_investment: float,
                        upper_price: float, lower_price: float, num_grids: int) -> Dict[str, Any]:
        """Execute a DCA grid strategy"""
        try:
            return self.grid_orders.execute_dca_grid(symbol, side, total_investment, upper_price, lower_price, num_grids)
        except Exception as e:
            self.logger.error(f"Error executing DCA grid: {e}")
            raise
    
    # Order Management
    def cancel_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """Cancel an order"""
        try:
            return self.client.cancel_order(symbol, order_id)
        except Exception as e:
            self.logger.error(f"Error cancelling order: {e}")
            raise
    
    def get_order_status(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """Get order status"""
        try:
            return self.client.get_order_status(symbol, order_id)
        except Exception as e:
            self.logger.error(f"Error getting order status: {e}")
            raise
    
    # Strategy Management
    def get_twap_status(self, twap_id: str) -> Optional[Dict[str, Any]]:
        """Get TWAP strategy status"""
        try:
            return self.twap_orders.get_twap_status(twap_id)
        except Exception as e:
            self.logger.error(f"Error getting TWAP status: {e}")
            raise
    
    def cancel_twap_strategy(self, twap_id: str) -> Dict[str, Any]:
        """Cancel a TWAP strategy"""
        try:
            return self.twap_orders.cancel_twap_strategy(twap_id)
        except Exception as e:
            self.logger.error(f"Error cancelling TWAP strategy: {e}")
            raise
    
    def get_grid_status(self, grid_id: str) -> Optional[Dict[str, Any]]:
        """Get grid strategy status"""
        try:
            return self.grid_orders.get_grid_status(grid_id)
        except Exception as e:
            self.logger.error(f"Error getting grid status: {e}")
            raise
    
    def stop_grid_strategy(self, grid_id: str) -> Dict[str, Any]:
        """Stop a grid strategy"""
        try:
            return self.grid_orders.stop_grid_strategy(grid_id)
        except Exception as e:
            self.logger.error(f"Error stopping grid strategy: {e}")
            raise
    
    def get_all_active_strategies(self) -> Dict[str, Any]:
        """Get all active strategies"""
        try:
            return {
                'twap_orders': self.twap_orders.get_all_twap_orders(),
                'grid_orders': self.grid_orders.get_all_active_grids()
            }
        except Exception as e:
            self.logger.error(f"Error getting all active strategies: {e}")
            raise 