#!/usr/bin/env python3
"""
Example usage of Binance Futures Order Bot
This script demonstrates how to use the bot programmatically
"""

import os
import sys
from dotenv import load_dotenv

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.bot import BinanceFuturesBot

def main():
    """Example usage of the trading bot"""
    
    # Load environment variables
    load_dotenv()
    
    try:
        # Initialize the bot
        print("Initializing Binance Futures Bot...")
        bot = BinanceFuturesBot()
        print("✓ Bot initialized successfully!")
        
        # Get current price
        symbol = "BTCUSDT"
        current_price = bot.get_mark_price(symbol)
        print(f"Current {symbol} price: ${current_price:,.2f}")
        
        # Example 1: Market Order
        print("\n=== Example 1: Market Order ===")
        try:
            # Place a small market buy order (0.001 BTC)
            result = bot.place_market_buy(symbol, 0.001)
            print(f"✓ Market buy order placed: Order ID {result['orderId']}")
        except Exception as e:
            print(f"✗ Market order failed: {e}")
        
        # Example 2: Limit Order
        print("\n=== Example 2: Limit Order ===")
        try:
            # Place a limit buy order 1% below current price
            limit_price = current_price * 0.99
            result = bot.place_limit_buy(symbol, 0.001, limit_price)
            print(f"✓ Limit buy order placed: Order ID {result['orderId']} at ${limit_price:,.2f}")
        except Exception as e:
            print(f"✗ Limit order failed: {e}")
        
        # Example 3: Buy Below Market
        print("\n=== Example 3: Buy Below Market ===")
        try:
            # Place a buy order 1% below current market price
            result = bot.place_buy_below_market(symbol, 0.001, 1.0)
            print(f"✓ Buy below market order placed: Order ID {result['orderId']}")
        except Exception as e:
            print(f"✗ Buy below market failed: {e}")
        
        # Example 4: Account Information
        print("\n=== Example 4: Account Information ===")
        try:
            account_info = bot.get_account_info()
            print(f"Total Wallet Balance: {account_info.get('totalWalletBalance', 'N/A')}")
            print(f"Total Unrealized Profit: {account_info.get('totalUnrealizedProfit', 'N/A')}")
            print(f"Total Margin Balance: {account_info.get('totalMarginBalance', 'N/A')}")
        except Exception as e:
            print(f"✗ Failed to get account info: {e}")
        
        # Example 5: Positions
        print("\n=== Example 5: Current Positions ===")
        try:
            positions = bot.get_position_info()
            if positions:
                for pos in positions:
                    if float(pos['positionAmt']) != 0:
                        print(f"Symbol: {pos['symbol']}")
                        print(f"Position Amount: {pos['positionAmt']}")
                        print(f"Entry Price: {pos['entryPrice']}")
                        print(f"Mark Price: {pos['markPrice']}")
                        print(f"Unrealized P&L: {pos['unRealizedProfit']}")
                        print("---")
            else:
                print("No open positions found")
        except Exception as e:
            print(f"✗ Failed to get positions: {e}")
        
        # Example 6: Open Orders
        print("\n=== Example 6: Open Orders ===")
        try:
            orders = bot.get_open_orders()
            if orders:
                print(f"Found {len(orders)} open orders:")
                for order in orders:
                    print(f"  - {order['symbol']} {order['side']} {order['type']} "
                          f"{order['origQty']} @ {order['price']}")
            else:
                print("No open orders found")
        except Exception as e:
            print(f"✗ Failed to get open orders: {e}")
        
        # Example 7: Advanced Orders (Stop-Limit)
        print("\n=== Example 7: Stop-Limit Order ===")
        try:
            # Place a stop-limit buy order
            stop_price = current_price * 1.02  # 2% above current price
            limit_price = current_price * 1.025  # 2.5% above current price
            result = bot.place_stop_limit_buy(symbol, 0.001, limit_price, stop_price)
            print(f"✓ Stop-limit buy order placed: Order ID {result['orderId']}")
        except Exception as e:
            print(f"✗ Stop-limit order failed: {e}")
        
        # Example 8: OCO Order
        print("\n=== Example 8: OCO Order ===")
        try:
            # Place a take-profit and stop-loss OCO order
            take_profit_price = current_price * 1.05  # 5% above current price
            stop_loss_price = current_price * 0.95   # 5% below current price
            result = bot.place_take_profit_stop_loss_oco(
                symbol, 0.001, take_profit_price, stop_loss_price
            )
            print(f"✓ OCO order placed: Order List ID {result.get('orderListId', 'N/A')}")
        except Exception as e:
            print(f"✗ OCO order failed: {e}")
        
        # Example 9: TWAP Strategy
        print("\n=== Example 9: TWAP Strategy ===")
        try:
            # Execute a TWAP strategy
            result = bot.execute_twap_strategy(
                symbol, "BUY", 0.002,  # symbol, side, total_quantity
                5, 5  # duration_minutes, num_chunks
            )
            print(f"✓ TWAP strategy executed: TWAP ID {result['twap_id']}")
        except Exception as e:
            print(f"✗ TWAP strategy failed: {e}")
        
        # Example 10: Grid Trading
        print("\n=== Example 10: Grid Trading ===")
        try:
            # Create and execute a grid strategy
            upper_price = current_price * 1.05
            lower_price = current_price * 0.95
            grid_config = bot.create_grid_strategy(
                symbol, "BUY", 0.002,  # symbol, side, total_quantity
                upper_price, lower_price, 5, "ARITHMETIC"  # upper, lower, grids, type
            )
            result = bot.execute_grid_strategy(grid_config)
            print(f"✓ Grid strategy executed: Grid ID {result['grid_id']}")
        except Exception as e:
            print(f"✗ Grid strategy failed: {e}")
        
        print("\n=== Example completed successfully! ===")
        
    except Exception as e:
        print(f"✗ Bot initialization failed: {e}")
        print("Please check your API credentials and network connection")

if __name__ == "__main__":
    main()
