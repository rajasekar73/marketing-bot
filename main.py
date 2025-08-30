#!/usr/bin/env python3
"""
Binance Futures Order Bot
Main entry point for the trading bot
"""

import sys
import os

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.cli import main

if __name__ == '__main__':
    main()
