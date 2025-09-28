import yfinance as yf
import pandas as pd
import streamlit as st
from datetime import datetime, timedelta

@st.cache_data(ttl=300)  # Cache for 5 minutes
def get_stock_info(symbol):
    """
    Get comprehensive stock information using yfinance
    
    Args:
        symbol (str): Stock ticker symbol
        
    Returns:
        dict: Stock information or error message
    """
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info
        
        # Check if we got valid data
        if not info or 'symbol' not in info:
            return {'error': f'No data found for symbol {symbol}'}
            
        return info
        
    except Exception as e:
        return {'error': f'Error fetching data for {symbol}: {str(e)}'}

@st.cache_data(ttl=300)
def get_stock_history(symbol, period="1y"):
    """
    Get stock price history
    
    Args:
        symbol (str): Stock ticker symbol
        period (str): Time period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
        
    Returns:
        pd.DataFrame: Historical stock data
    """
    try:
        ticker = yf.Ticker(symbol)
        history = ticker.history(period=period)
        
        if history.empty:
            return None
            
        return history
        
    except Exception as e:
        st.error(f"Error fetching history for {symbol}: {str(e)}")
        return None

@st.cache_data(ttl=300)
def get_financial_statements(symbol):
    """
    Get financial statements (income statement, balance sheet, cash flow)
    
    Args:
        symbol (str): Stock ticker symbol
        
    Returns:
        dict: Financial statements
    """
    try:
        ticker = yf.Ticker(symbol)
        
        statements = {
            'income_statement': ticker.financials,
            'balance_sheet': ticker.balance_sheet,
            'cash_flow': ticker.cashflow,
            'quarterly_income': ticker.quarterly_financials,
            'quarterly_balance': ticker.quarterly_balance_sheet,
            'quarterly_cashflow': ticker.quarterly_cashflow
        }
        
        return statements
        
    except Exception as e:
        st.error(f"Error fetching financial statements for {symbol}: {str(e)}")
        return None

@st.cache_data(ttl=600)  # Cache for 10 minutes
def get_earnings_calendar(symbol):
    """
    Get earnings calendar and quarterly results
    
    Args:
        symbol (str): Stock ticker symbol
        
    Returns:
        dict: Earnings data
    """
    try:
        ticker = yf.Ticker(symbol)
        
        earnings_data = {
            'calendar': ticker.calendar,
            'earnings': ticker.earnings,
            'quarterly_earnings': ticker.quarterly_earnings
        }
        
        return earnings_data
        
    except Exception as e:
        st.error(f"Error fetching earnings data for {symbol}: {str(e)}")
        return None

@st.cache_data(ttl=3600)  # Cache for 1 hour
def get_analyst_recommendations(symbol):
    """
    Get analyst recommendations and price targets
    
    Args:
        symbol (str): Stock ticker symbol
        
    Returns:
        dict: Analyst data
    """
    try:
        ticker = yf.Ticker(symbol)
        
        recommendations = {
            'recommendations': ticker.recommendations,
            'upgrades_downgrades': ticker.upgrades_downgrades,
        }
        
        return recommendations
        
    except Exception as e:
        st.error(f"Error fetching analyst data for {symbol}: {str(e)}")
        return None

def format_large_number(num):
    """
    Format large numbers for display
    
    Args:
        num (float): Number to format
        
    Returns:
        str: Formatted number
    """
    if num is None:
        return "N/A"
        
    try:
        if abs(num) >= 1e12:
            return f"${num/1e12:.2f}T"
        elif abs(num) >= 1e9:
            return f"${num/1e9:.2f}B"
        elif abs(num) >= 1e6:
            return f"${num/1e6:.2f}M"
        elif abs(num) >= 1e3:
            return f"${num/1e3:.2f}K"
        else:
            return f"${num:.2f}"
    except:
        return "N/A"

def calculate_price_change(current_price, previous_price):
    """
    Calculate price change and percentage change
    
    Args:
        current_price (float): Current price
        previous_price (float): Previous price
        
    Returns:
        tuple: (absolute_change, percentage_change)
    """
    try:
        if current_price is None or previous_price is None:
            return None, None
            
        abs_change = current_price - previous_price
        pct_change = (abs_change / previous_price) * 100
        
        return abs_change, pct_change
        
    except:
        return None, None
