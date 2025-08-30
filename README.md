# Binance Futures Order Bot

A comprehensive CLI-based trading bot for Binance USDT-M Futures that supports multiple order types with robust logging, validation, and documentation.

## Features

### Core Orders (Mandatory)
- **Market Orders**: Instant execution at current market price
- **Limit Orders**: Execution at specified price or better

### Advanced Orders (Bonus Features)
- **Stop-Limit Orders**: Trigger limit orders when stop price is hit
- **OCO (One-Cancels-the-Other)**: Place take-profit and stop-loss simultaneously
- **TWAP (Time-Weighted Average Price)**: Split large orders into smaller chunks over time
- **Grid Orders**: Automated buy-low/sell-high within a price range

### Additional Features
- **Comprehensive Validation**: Input validation for symbols, quantities, prices
- **Structured Logging**: All actions logged with timestamps and error traces
- **Error Handling**: Robust error handling with retry mechanisms
- **Interactive CLI**: User-friendly command-line interface
- **Risk Management**: Built-in position sizing and risk controls

## Installation

### Prerequisites
- Python 3.8 or higher
- Binance account with API access
- Testnet account (recommended for testing)

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd binance-futures-bot
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   Create a `.env` file in the project root:
   ```env
   BINANCE_API_KEY=your_api_key_here
   BINANCE_API_SECRET=your_api_secret_here
   BINANCE_TESTNET=true
   DEFAULT_LEVERAGE=1
   LOG_LEVEL=INFO
   ```

4. **Get Binance API credentials**
   - Go to [Binance](https://www.binance.com)
   - Create API key and secret
   - Enable Futures trading permissions
   - For testing, use [Binance Testnet](https://testnet.binancefuture.com)

## Usage

### Basic Usage

1. **Start the bot**
   ```bash
   python main.py
   ```

2. **Interactive Menu**
   The bot provides an interactive menu with the following options:
   - Market Orders
   - Limit Orders
   - Stop-Limit Orders (Advanced)
   - OCO Orders (Advanced)
   - TWAP Strategy (Advanced)
   - Grid Trading (Advanced)
   - Account & Positions
   - Order Management

### Command Line Options

```bash
python main.py --symbol BTCUSDT --testnet
```

Options:
- `--symbol`: Default trading symbol (default: BTCUSDT)
- `--testnet`: Use Binance testnet (recommended for testing)

### Examples

#### Market Orders
```python
from src.bot import BinanceFuturesBot

bot = BinanceFuturesBot()

# Market buy order
result = bot.place_market_buy("BTCUSDT", 0.001)

# Market sell order
result = bot.place_market_sell("BTCUSDT", 0.001)

# Market order by value
result = bot.place_market_order_by_value("BTCUSDT", "BUY", 100)  # 100 USDT
```

#### Limit Orders
```python
# Limit buy order
result = bot.place_limit_buy("BTCUSDT", 0.001, 50000)

# Limit sell order
result = bot.place_limit_sell("BTCUSDT", 0.001, 51000)

# Buy below market (1% below current price)
result = bot.place_buy_below_market("BTCUSDT", 0.001, 1.0)

# Sell above market (1% above current price)
result = bot.place_sell_above_market("BTCUSDT", 0.001, 1.0)
```

#### Advanced Orders

**Stop-Limit Orders**
```python
# Stop-limit buy order
result = bot.place_stop_limit_buy("BTCUSDT", 0.001, 50000, 49500)

# Stop-loss limit order
result = bot.place_stop_loss_limit("BTCUSDT", 0.001, 49000, 48900)
```

**OCO Orders**
```python
# Take-profit and stop-loss OCO
result = bot.place_take_profit_stop_loss_oco(
    "BTCUSDT", 0.001, 51000, 49000
)
```

**TWAP Strategy**
```python
# Execute TWAP strategy
result = bot.execute_twap_strategy(
    "BTCUSDT", "BUY", 0.01,  # symbol, side, total_quantity
    60, 10  # duration_minutes, num_chunks
)
```

**Grid Trading**
```python
# Create and execute grid strategy
grid_config = bot.create_grid_strategy(
    "BTCUSDT", "BUY", 0.01,  # symbol, side, total_quantity
    51000, 49000, 10, "ARITHMETIC"  # upper_price, lower_price, num_grids, grid_type
)
result = bot.execute_grid_strategy(grid_config)
```

## Project Structure

```
[project_root]/
├── src/
│   ├── __init__.py
│   ├── config.py          # Configuration management
│   ├── utils.py           # Utility functions and validation
│   ├── client.py          # Binance API client wrapper
│   ├── market_orders.py   # Market order implementations
│   ├── limit_orders.py    # Limit order implementations
│   ├── bot.py             # Main bot interface
│   ├── cli.py             # Command-line interface
│   └── advanced/
│       ├── __init__.py
│       ├── stop_limit.py  # Stop-limit order implementations
│       ├── oco.py         # OCO order implementations
│       ├── twap.py        # TWAP strategy implementations
│       └── grid.py        # Grid trading implementations
├── requirements.txt       # Python dependencies
├── main.py               # Main entry point
├── bot.log               # Log file (generated at runtime)
└── README.md             # This file
```

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `BINANCE_API_KEY` | Your Binance API key | Required |
| `BINANCE_API_SECRET` | Your Binance API secret | Required |
| `BINANCE_TESTNET` | Use testnet (true/false) | true |
| `DEFAULT_LEVERAGE` | Default leverage for positions | 1 |
| `MAX_RETRIES` | Maximum retry attempts | 3 |
| `RETRY_DELAY` | Delay between retries (seconds) | 1.0 |
| `LOG_LEVEL` | Logging level | INFO |

### Logging

The bot creates a `bot.log` file with structured logging including:
- Order placements and executions
- Error traces and stack traces
- API responses and status updates
- Strategy execution details

## Risk Management

### Built-in Safety Features
- Input validation for all parameters
- Minimum order size checks
- Leverage limits
- Position size calculations
- Error handling and retry mechanisms

### Best Practices
1. **Always test on testnet first**
2. **Start with small position sizes**
3. **Monitor your positions regularly**
4. **Set appropriate stop-losses**
5. **Don't risk more than you can afford to lose**

## API Limits

The bot respects Binance API rate limits:
- 1200 requests per minute for most endpoints
- 10 requests per second for order endpoints
- Automatic retry with exponential backoff

## Error Handling

The bot includes comprehensive error handling:
- **ValidationError**: Invalid input parameters
- **BinanceAPIException**: API-related errors
- **BinanceOrderException**: Order-specific errors
- **NetworkError**: Connection issues
- **Retry mechanisms**: Automatic retry for transient errors

## Testing

### Testnet Setup
1. Create account at [Binance Testnet](https://testnet.binancefuture.com)
2. Get testnet API credentials
3. Set `BINANCE_TESTNET=true` in your `.env` file
4. Test all features with small amounts

### Example Test Commands
```bash
# Test market order
python main.py --symbol BTCUSDT --testnet

# Test limit order
python main.py --symbol ETHUSDT --testnet
```

## Troubleshooting

### Common Issues

1. **API Key Error**
   - Verify API key and secret are correct
   - Ensure API key has Futures trading permissions
   - Check if using correct environment (mainnet vs testnet)

2. **Order Validation Error**
   - Check symbol format (must end with USDT)
   - Verify quantity meets minimum requirements
   - Ensure price is within valid range

3. **Connection Error**
   - Check internet connection
   - Verify Binance API is accessible
   - Check firewall settings

4. **Rate Limit Error**
   - Reduce order frequency
   - Implement delays between orders
   - Use batch operations when possible

### Debug Mode

Enable debug logging by setting:
```env
LOG_LEVEL=DEBUG
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is for educational purposes. Use at your own risk. Trading cryptocurrencies involves substantial risk of loss.

## Disclaimer

This software is provided "as is" without warranty. The authors are not responsible for any financial losses incurred through the use of this software. Cryptocurrency trading involves substantial risk and may not be suitable for all investors.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review the logs in `bot.log`
3. Create an issue on GitHub
4. Ensure you're using the latest version

## Changelog

### Version 1.0.0
- Initial release
- Core market and limit orders
- Advanced order types (Stop-Limit, OCO, TWAP, Grid)
- Interactive CLI interface
- Comprehensive logging and validation
- Error handling and retry mechanisms
