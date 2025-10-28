# ============================================================================
# FILE 4: market_data.py - Real-time Market Data with yFinance
# ============================================================================

import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta

class MarketDataProvider:
    """Handles real-time market data retrieval"""
    
    @staticmethod
    def get_stock_info(ticker: str):
        """Get comprehensive stock information"""
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            
            return {
                'symbol': ticker.upper(),
                'name': info.get('longName', 'N/A'),
                'price': info.get('currentPrice', info.get('regularMarketPrice', 0)),
                'change': info.get('regularMarketChange', 0),
                'change_percent': info.get('regularMarketChangePercent', 0),
                'volume': info.get('volume', 0),
                'market_cap': info.get('marketCap', 0),
                'pe_ratio': info.get('trailingPE', 'N/A'),
                'div_yield': info.get('dividendYield', 0),
                'week_52_high': info.get('fiftyTwoWeekHigh', 0),
                'week_52_low': info.get('fiftyTwoWeekLow', 0),
                'sector': info.get('sector', 'N/A'),
                'industry': info.get('industry', 'N/A')
            }
        except Exception as e:
            return {'error': f"Failed to fetch data for {ticker}: {str(e)}"}
    
    @staticmethod
    def get_historical_data(ticker: str, period: str = "1mo"):
        """Get historical price data"""
        try:
            stock = yf.Ticker(ticker)
            hist = stock.history(period=period)
            return hist
        except Exception as e:
            return pd.DataFrame()
    
    @staticmethod
    def get_market_trends():
        """Get major market indices"""
        indices = {
            'S&P 500': '^GSPC',
            'Dow Jones': '^DJI',
            'NASDAQ': '^IXIC',
            'Russell 2000': '^RUT'
        }
        
        trends = {}
        for name, ticker in indices.items():
            try:
                data = MarketDataProvider.get_stock_info(ticker)
                trends[name] = {
                    'price': data.get('price', 0),
                    'change': data.get('change', 0),
                    'change_percent': data.get('change_percent', 0)
                }
            except:
                trends[name] = {'error': 'Data unavailable'}
        
        return trends
