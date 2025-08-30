import re
import time
from typing import Dict, Any, Optional
from decimal import Decimal, ROUND_DOWN
import logging

logger = logging.getLogger('BinanceBot')

class ValidationError(Exception):
    """Custom exception for validation errors"""
    pass

def validate_symbol(symbol: str) -> bool:
    """Validate trading symbol format"""
    if not symbol:
        raise ValidationError("Symbol cannot be empty")
    
    # Check if symbol follows Binance format (e.g., BTCUSDT, ETHUSDT)
    if not re.match(r'^[A-Z0-9]+USDT$', symbol):
        raise ValidationError(f"Invalid symbol format: {symbol}. Must end with USDT")
    
    return True

def validate_quantity(quantity: float, symbol: str = None) -> bool:
    """Validate order quantity"""
    if quantity <= 0:
        raise ValidationError("Quantity must be greater than 0")
    
    if quantity < 0.001:  # Minimum quantity for most pairs
        raise ValidationError("Quantity is too small (minimum 0.001)")
    
    return True

def validate_price(price: float) -> bool:
    """Validate order price"""
    if price <= 0:
        raise ValidationError("Price must be greater than 0")
    
    return True

def validate_side(side: str) -> bool:
    """Validate order side"""
    side = side.upper()
    if side not in ['BUY', 'SELL']:
        raise ValidationError(f"Invalid side: {side}. Must be BUY or SELL")
    
    return True

def validate_order_type(order_type: str) -> bool:
    """Validate order type"""
    valid_types = ['MARKET', 'LIMIT', 'STOP_MARKET', 'STOP_LIMIT', 'TAKE_PROFIT_MARKET', 
                   'TAKE_PROFIT_LIMIT', 'TRAILING_STOP_MARKET']
    
    if order_type.upper() not in valid_types:
        raise ValidationError(f"Invalid order type: {order_type}. Valid types: {valid_types}")
    
    return True

def format_quantity(quantity: float, precision: int = 3) -> str:
    """Format quantity with specified precision"""
    return f"{quantity:.{precision}f}"

def format_price(price: float, precision: int = 2) -> str:
    """Format price with specified precision"""
    return f"{price:.{precision}f}"

def round_step_size(quantity: float, step_size: float) -> float:
    """Round quantity to valid step size"""
    precision = len(str(step_size).split('.')[-1]) if '.' in str(step_size) else 0
    return round(quantity, precision)

def calculate_notional_value(quantity: float, price: float) -> float:
    """Calculate notional value of order"""
    return quantity * price

def retry_on_error(max_retries: int = 3, delay: float = 1.0):
    """Decorator to retry functions on error"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_retries - 1:
                        logger.error(f"Final attempt failed for {func.__name__}: {e}")
                        raise
                    logger.warning(f"Attempt {attempt + 1} failed for {func.__name__}: {e}")
                    time.sleep(delay)
            return None
        return wrapper
    return decorator

def log_order_action(action: str, order_data: Dict[str, Any], result: Optional[Dict] = None):
    """Log order actions with structured format"""
    log_entry = {
        'timestamp': time.time(),
        'action': action,
        'order_data': order_data,
        'result': result
    }
    
    if result:
        logger.info(f"Order {action} successful: {result.get('orderId', 'N/A')}")
    else:
        logger.info(f"Order {action} initiated: {order_data}")

def calculate_position_size(account_balance: float, risk_percentage: float, 
                          entry_price: float, stop_loss_price: float) -> float:
    """Calculate position size based on risk management"""
    if risk_percentage <= 0 or risk_percentage > 100:
        raise ValidationError("Risk percentage must be between 0 and 100")
    
    risk_amount = account_balance * (risk_percentage / 100)
    price_difference = abs(entry_price - stop_loss_price)
    
    if price_difference == 0:
        raise ValidationError("Entry price and stop loss price cannot be the same")
    
    position_size = risk_amount / price_difference
    return position_size

def validate_time_in_force(time_in_force: str) -> bool:
    """Validate time in force parameter"""
    valid_tif = ['GTC', 'IOC', 'FOK', 'GTX']
    if time_in_force.upper() not in valid_tif:
        raise ValidationError(f"Invalid time in force: {time_in_force}. Valid values: {valid_tif}")
    
    return True 