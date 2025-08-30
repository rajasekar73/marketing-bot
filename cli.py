#!/usr/bin/env python3
"""
Binance Futures Order Bot CLI
Interactive command-line interface for trading on Binance Futures
"""

import argparse
import sys
import time
from typing import Dict, Any
from colorama import init, Fore, Back, Style
from tabulate import tabulate

from .bot import BinanceFuturesBot
from .config import Config

# Initialize colorama for cross-platform colored output
init(autoreset=True)

class BinanceBotCLI:
    """Command-line interface for Binance Futures Bot"""
    
    def __init__(self):
        """Initialize the CLI"""
        self.bot = None
        self.current_symbol = "BTCUSDT"
        
    def print_banner(self):
        """Print the bot banner"""
        banner = f"""
{Fore.CYAN}╔══════════════════════════════════════════════════════════════╗
║                    {Fore.YELLOW}Binance Futures Order Bot{Fore.CYAN}                    ║
║                        {Fore.GREEN}Advanced Trading Interface{Fore.CYAN}                        ║
╚══════════════════════════════════════════════════════════════╝
        """
        print(banner)
    
    def print_menu(self):
        """Print the main menu"""
        menu = f"""
{Fore.YELLOW}=== Main Menu ==={Style.RESET_ALL}
{Fore.CYAN}1.{Style.RESET_ALL}  Market Orders
{Fore.CYAN}2.{Style.RESET_ALL}  Limit Orders  
{Fore.CYAN}3.{Style.RESET_ALL}  Stop-Limit Orders
{Fore.CYAN}4.{Style.RESET_ALL}  OCO Orders
{Fore.CYAN}5.{Style.RESET_ALL}  TWAP Strategy
{Fore.CYAN}6.{Style.RESET_ALL}  Grid Trading
{Fore.CYAN}7.{Style.RESET_ALL}  Account & Positions
{Fore.CYAN}8.{Style.RESET_ALL}  Order Management
{Fore.CYAN}9.{Style.RESET_ALL}  Change Symbol (Current: {self.current_symbol})
{Fore.CYAN}0.{Style.RESET_ALL}  Exit

{Fore.GREEN}Enter your choice:{Style.RESET_ALL} """
        return input(menu)
    
    def initialize_bot(self):
        """Initialize the trading bot"""
        try:
            print(f"{Fore.YELLOW}Initializing Binance Futures Bot...{Style.RESET_ALL}")
            self.bot = BinanceFuturesBot()
            print(f"{Fore.GREEN}✓ Bot initialized successfully!{Style.RESET_ALL}")
            return True
        except Exception as e:
            print(f"{Fore.RED}✗ Failed to initialize bot: {e}{Style.RESET_ALL}")
            return False
    
    def market_orders_menu(self):
        """Market orders submenu"""
        while True:
            menu = f"""
{Fore.YELLOW}=== Market Orders ==={Style.RESET_ALL}
{Fore.CYAN}1.{Style.RESET_ALL}  Market Buy
{Fore.CYAN}2.{Style.RESET_ALL}  Market Sell
{Fore.CYAN}3.{Style.RESET_ALL}  Market Order by Value
{Fore.CYAN}4.{Style.RESET_ALL}  Close Position
{Fore.CYAN}0.{Style.RESET_ALL}  Back to Main Menu

{Fore.GREEN}Enter your choice:{Style.RESET_ALL} """
            
            choice = input(menu)
            
            if choice == '1':
                self.place_market_buy()
            elif choice == '2':
                self.place_market_sell()
            elif choice == '3':
                self.place_market_order_by_value()
            elif choice == '4':
                self.close_position()
            elif choice == '0':
                break
            else:
                print(f"{Fore.RED}Invalid choice!{Style.RESET_ALL}")
    
    def place_market_buy(self):
        """Place a market buy order"""
        try:
            print(f"\n{Fore.YELLOW}=== Market Buy Order ==={Style.RESET_ALL}")
            quantity = float(input(f"Enter quantity for {self.current_symbol}: "))
            
            result = self.bot.place_market_buy(self.current_symbol, quantity)
            print(f"{Fore.GREEN}✓ Market buy order placed successfully!{Style.RESET_ALL}")
            print(f"Order ID: {result['orderId']}")
            
        except Exception as e:
            print(f"{Fore.RED}✗ Error placing market buy order: {e}{Style.RESET_ALL}")
    
    def place_market_sell(self):
        """Place a market sell order"""
        try:
            print(f"\n{Fore.YELLOW}=== Market Sell Order ==={Style.RESET_ALL}")
            quantity = float(input(f"Enter quantity for {self.current_symbol}: "))
            
            result = self.bot.place_market_sell(self.current_symbol, quantity)
            print(f"{Fore.GREEN}✓ Market sell order placed successfully!{Style.RESET_ALL}")
            print(f"Order ID: {result['orderId']}")
            
        except Exception as e:
            print(f"{Fore.RED}✗ Error placing market sell order: {e}{Style.RESET_ALL}")
    
    def place_market_order_by_value(self):
        """Place a market order by value"""
        try:
            print(f"\n{Fore.YELLOW}=== Market Order by Value ==={Style.RESET_ALL}")
            side = input("Enter side (BUY/SELL): ").upper()
            value = float(input("Enter value in USDT: "))
            
            result = self.bot.place_market_order_by_value(self.current_symbol, side, value)
            print(f"{Fore.GREEN}✓ Market order by value placed successfully!{Style.RESET_ALL}")
            print(f"Order ID: {result['orderId']}")
            
        except Exception as e:
            print(f"{Fore.RED}✗ Error placing market order by value: {e}{Style.RESET_ALL}")
    
    def close_position(self):
        """Close current position"""
        try:
            print(f"\n{Fore.YELLOW}=== Close Position ==={Style.RESET_ALL}")
            result = self.bot.close_position(self.current_symbol)
            print(f"{Fore.GREEN}✓ Position closed successfully!{Style.RESET_ALL}")
            
        except Exception as e:
            print(f"{Fore.RED}✗ Error closing position: {e}{Style.RESET_ALL}")
    
    def limit_orders_menu(self):
        """Limit orders submenu"""
        while True:
            menu = f"""
{Fore.YELLOW}=== Limit Orders ==={Style.RESET_ALL}
{Fore.CYAN}1.{Style.RESET_ALL}  Limit Buy
{Fore.CYAN}2.{Style.RESET_ALL}  Limit Sell
{Fore.CYAN}3.{Style.RESET_ALL}  Buy Below Market
{Fore.CYAN}4.{Style.RESET_ALL}  Sell Above Market
{Fore.CYAN}0.{Style.RESET_ALL}  Back to Main Menu

{Fore.GREEN}Enter your choice:{Style.RESET_ALL} """
            
            choice = input(menu)
            
            if choice == '1':
                self.place_limit_buy()
            elif choice == '2':
                self.place_limit_sell()
            elif choice == '3':
                self.place_buy_below_market()
            elif choice == '4':
                self.place_sell_above_market()
            elif choice == '0':
                break
            else:
                print(f"{Fore.RED}Invalid choice!{Style.RESET_ALL}")
    
    def place_limit_buy(self):
        """Place a limit buy order"""
        try:
            print(f"\n{Fore.YELLOW}=== Limit Buy Order ==={Style.RESET_ALL}")
            quantity = float(input(f"Enter quantity for {self.current_symbol}: "))
            price = float(input("Enter limit price: "))
            
            result = self.bot.place_limit_buy(self.current_symbol, quantity, price)
            print(f"{Fore.GREEN}✓ Limit buy order placed successfully!{Style.RESET_ALL}")
            print(f"Order ID: {result['orderId']}")
            
        except Exception as e:
            print(f"{Fore.RED}✗ Error placing limit buy order: {e}{Style.RESET_ALL}")
    
    def place_limit_sell(self):
        """Place a limit sell order"""
        try:
            print(f"\n{Fore.YELLOW}=== Limit Sell Order ==={Style.RESET_ALL}")
            quantity = float(input(f"Enter quantity for {self.current_symbol}: "))
            price = float(input("Enter limit price: "))
            
            result = self.bot.place_limit_sell(self.current_symbol, quantity, price)
            print(f"{Fore.GREEN}✓ Limit sell order placed successfully!{Style.RESET_ALL}")
            print(f"Order ID: {result['orderId']}")
            
        except Exception as e:
            print(f"{Fore.RED}✗ Error placing limit sell order: {e}{Style.RESET_ALL}")
    
    def place_buy_below_market(self):
        """Place a buy order below market price"""
        try:
            print(f"\n{Fore.YELLOW}=== Buy Below Market ==={Style.RESET_ALL}")
            quantity = float(input(f"Enter quantity for {self.current_symbol}: "))
            offset = float(input("Enter price offset percentage (e.g., 1.0 for 1%): "))
            
            result = self.bot.place_buy_below_market(self.current_symbol, quantity, offset)
            print(f"{Fore.GREEN}✓ Buy below market order placed successfully!{Style.RESET_ALL}")
            print(f"Order ID: {result['orderId']}")
            
        except Exception as e:
            print(f"{Fore.RED}✗ Error placing buy below market order: {e}{Style.RESET_ALL}")
    
    def place_sell_above_market(self):
        """Place a sell order above market price"""
        try:
            print(f"\n{Fore.YELLOW}=== Sell Above Market ==={Style.RESET_ALL}")
            quantity = float(input(f"Enter quantity for {self.current_symbol}: "))
            offset = float(input("Enter price offset percentage (e.g., 1.0 for 1%): "))
            
            result = self.bot.place_sell_above_market(self.current_symbol, quantity, offset)
            print(f"{Fore.GREEN}✓ Sell above market order placed successfully!{Style.RESET_ALL}")
            print(f"Order ID: {result['orderId']}")
            
        except Exception as e:
            print(f"{Fore.RED}✗ Error placing sell above market order: {e}{Style.RESET_ALL}")
    
    def account_positions_menu(self):
        """Account and positions submenu"""
        while True:
            menu = f"""
{Fore.YELLOW}=== Account & Positions ==={Style.RESET_ALL}
{Fore.CYAN}1.{Style.RESET_ALL}  View Account Info
{Fore.CYAN}2.{Style.RESET_ALL}  View Positions
{Fore.CYAN}3.{Style.RESET_ALL}  View Open Orders
{Fore.CYAN}4.{Style.RESET_ALL}  Get Current Price
{Fore.CYAN}0.{Style.RESET_ALL}  Back to Main Menu

{Fore.GREEN}Enter your choice:{Style.RESET_ALL} """
            
            choice = input(menu)
            
            if choice == '1':
                self.view_account_info()
            elif choice == '2':
                self.view_positions()
            elif choice == '3':
                self.view_open_orders()
            elif choice == '4':
                self.get_current_price()
            elif choice == '0':
                break
            else:
                print(f"{Fore.RED}Invalid choice!{Style.RESET_ALL}")
    
    def view_account_info(self):
        """View account information"""
        try:
            print(f"\n{Fore.YELLOW}=== Account Information ==={Style.RESET_ALL}")
            account_info = self.bot.get_account_info()
            
            print(f"{Fore.GREEN}Account Information:{Style.RESET_ALL}")
            print(f"Total Wallet Balance: {account_info.get('totalWalletBalance', 'N/A')}")
            print(f"Total Unrealized Profit: {account_info.get('totalUnrealizedProfit', 'N/A')}")
            print(f"Total Margin Balance: {account_info.get('totalMarginBalance', 'N/A')}")
            
        except Exception as e:
            print(f"{Fore.RED}✗ Error viewing account info: {e}{Style.RESET_ALL}")
    
    def view_positions(self):
        """View current positions"""
        try:
            print(f"\n{Fore.YELLOW}=== Current Positions ==={Style.RESET_ALL}")
            positions = self.bot.get_position_info()
            
            if positions:
                table_data = []
                for pos in positions:
                    if float(pos['positionAmt']) != 0:  # Only show non-zero positions
                        table_data.append([
                            pos['symbol'],
                            pos['positionAmt'],
                            pos['entryPrice'],
                            pos['markPrice'],
                            pos['unRealizedProfit']
                        ])
                
                if table_data:
                    headers = ['Symbol', 'Position Amt', 'Entry Price', 'Mark Price', 'Unrealized P&L']
                    print(tabulate(table_data, headers=headers, tablefmt='grid'))
                else:
                    print(f"{Fore.YELLOW}No open positions found.{Style.RESET_ALL}")
            else:
                print(f"{Fore.YELLOW}No positions found.{Style.RESET_ALL}")
            
        except Exception as e:
            print(f"{Fore.RED}✗ Error viewing positions: {e}{Style.RESET_ALL}")
    
    def view_open_orders(self):
        """View open orders"""
        try:
            print(f"\n{Fore.YELLOW}=== Open Orders ==={Style.RESET_ALL}")
            orders = self.bot.get_open_orders()
            
            if orders:
                table_data = []
                for order in orders:
                    table_data.append([
                        order['symbol'],
                        order['side'],
                        order['type'],
                        order['origQty'],
                        order['price'],
                        order['status']
                    ])
                
                headers = ['Symbol', 'Side', 'Type', 'Quantity', 'Price', 'Status']
                print(tabulate(table_data, headers=headers, tablefmt='grid'))
            else:
                print(f"{Fore.YELLOW}No open orders found.{Style.RESET_ALL}")
            
        except Exception as e:
            print(f"{Fore.RED}✗ Error viewing open orders: {e}{Style.RESET_ALL}")
    
    def get_current_price(self):
        """Get current price for symbol"""
        try:
            print(f"\n{Fore.YELLOW}=== Current Price ==={Style.RESET_ALL}")
            price = self.bot.get_mark_price(self.current_symbol)
            print(f"{Fore.GREEN}Current {self.current_symbol} price: {price}{Style.RESET_ALL}")
            
        except Exception as e:
            print(f"{Fore.RED}✗ Error getting current price: {e}{Style.RESET_ALL}")
    
    def change_symbol(self):
        """Change the current trading symbol"""
        try:
            print(f"\n{Fore.YELLOW}=== Change Symbol ==={Style.RESET_ALL}")
            print(f"Current symbol: {self.current_symbol}")
            new_symbol = input("Enter new symbol (e.g., BTCUSDT, ETHUSDT): ").upper()
            
            if new_symbol:
                self.current_symbol = new_symbol
                print(f"{Fore.GREEN}✓ Symbol changed to {self.current_symbol}{Style.RESET_ALL}")
            else:
                print(f"{Fore.YELLOW}Symbol unchanged.{Style.RESET_ALL}")
            
        except Exception as e:
            print(f"{Fore.RED}✗ Error changing symbol: {e}{Style.RESET_ALL}")
    
    def run(self):
        """Run the CLI interface"""
        try:
            self.print_banner()
            
            # Initialize bot
            if not self.initialize_bot():
                return
            
            # Main menu loop
            while True:
                choice = self.print_menu()
                
                if choice == '1':
                    self.market_orders_menu()
                elif choice == '2':
                    self.limit_orders_menu()
                elif choice == '3':
                    print(f"{Fore.YELLOW}Stop-Limit Orders - Advanced feature (implemented in bot.py){Style.RESET_ALL}")
                elif choice == '4':
                    print(f"{Fore.YELLOW}OCO Orders - Advanced feature (implemented in bot.py){Style.RESET_ALL}")
                elif choice == '5':
                    print(f"{Fore.YELLOW}TWAP Strategy - Advanced feature (implemented in bot.py){Style.RESET_ALL}")
                elif choice == '6':
                    print(f"{Fore.YELLOW}Grid Trading - Advanced feature (implemented in bot.py){Style.RESET_ALL}")
                elif choice == '7':
                    self.account_positions_menu()
                elif choice == '8':
                    print(f"{Fore.YELLOW}Order Management - Basic features available{Style.RESET_ALL}")
                elif choice == '9':
                    self.change_symbol()
                elif choice == '0':
                    print(f"{Fore.YELLOW}Thank you for using Binance Futures Order Bot!{Style.RESET_ALL}")
                    break
                else:
                    print(f"{Fore.RED}Invalid choice! Please try again.{Style.RESET_ALL}")
                
                print()  # Add spacing between menu iterations
                
        except KeyboardInterrupt:
            print(f"\n{Fore.YELLOW}Bot interrupted by user. Exiting...{Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.RED}Unexpected error: {e}{Style.RESET_ALL}")

def main():
    """Main entry point for CLI"""
    parser = argparse.ArgumentParser(description='Binance Futures Order Bot CLI')
    parser.add_argument('--symbol', default='BTCUSDT', help='Default trading symbol')
    parser.add_argument('--testnet', action='store_true', help='Use testnet')
    
    args = parser.parse_args()
    
    cli = BinanceBotCLI()
    cli.current_symbol = args.symbol.upper()
    
    cli.run()

if __name__ == '__main__':
    main()
