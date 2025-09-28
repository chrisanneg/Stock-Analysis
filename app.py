import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import os
from datetime import datetime, timedelta
from utils.stock_data import get_stock_info, get_stock_history
from utils.financial_ratios import calculate_all_ratios
from utils.ai_agent import get_stock_recommendation

# Load environment variables from .env file if it exists
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    # dotenv not installed, skip loading .env file
    pass

# Page configuration
st.set_page_config(
    page_title="AI-Powered Stock Analysis Platform",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Main page title and description
st.title("🚀 AI-Powered Financial Stock Analysis Platform")
st.markdown("""
Welcome to your comprehensive stock analysis tool powered by Gemini AI. 
Navigate through different sections using the sidebar to explore stocks, get AI insights, and make informed investment decisions.
""")

# Sidebar navigation info
st.sidebar.title("📊 Navigation")
st.sidebar.markdown("""
Use the pages in the sidebar to access:
- **Stock Analysis**: Overview and key metrics
- **AI Chat Agent**: Get personalized investment insights
- **Peer Comparison**: Compare with industry peers
- **Financial Ratios**: Comprehensive ratio analysis
- **Balance Sheet**: Deep dive into financials
""")

# AI Status indicator
api_key = os.environ.get("GEMINI_API_KEY")
if api_key and api_key != "your-api-key-here":
    st.sidebar.success("🤖 AI Features: Enabled")
else:
    st.sidebar.warning("⚠️ AI Features: Disabled (No API Key)")

# Quick stock overview on main page
st.header("Quick Stock Overview")

# Stock input
col1, col2 = st.columns([2, 1])
with col1:
    symbol = st.text_input("Enter Stock Symbol", value="AAPL", help="Enter a valid stock ticker symbol (e.g., AAPL, GOOGL, MSFT)")
with col2:
    if st.button("Analyze Stock", type="primary"):
        if symbol:
            st.session_state.current_symbol = symbol.upper()

# Display quick overview if symbol is provided
if symbol:
    try:
        with st.spinner(f"Fetching data for {symbol.upper()}..."):
            stock_info = get_stock_info(symbol.upper())
            
        if stock_info and 'error' not in stock_info:
            # Display basic info in columns
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric(
                    "Current Price", 
                    f"${stock_info.get('currentPrice', 'N/A'):.2f}" if stock_info.get('currentPrice') else "N/A",
                    f"{stock_info.get('regularMarketChangePercent', 0):.2f}%" if stock_info.get('regularMarketChangePercent') else None
                )
            
            with col2:
                st.metric("Market Cap", f"${stock_info.get('marketCap', 0)/1e9:.2f}B" if stock_info.get('marketCap') else "N/A")
            
            with col3:
                st.metric("P/E Ratio", f"{stock_info.get('trailingPE', 'N/A'):.2f}" if stock_info.get('trailingPE') else "N/A")
            
            with col4:
                st.metric("52W High", f"${stock_info.get('fiftyTwoWeekHigh', 'N/A'):.2f}" if stock_info.get('fiftyTwoWeekHigh') else "N/A")
            
            # Company info
            st.subheader(f"{stock_info.get('longName', symbol.upper())}")
            st.write(f"**Sector:** {stock_info.get('sector', 'N/A')}")
            st.write(f"**Industry:** {stock_info.get('industry', 'N/A')}")
            
            # Quick chart
            history = get_stock_history(symbol.upper(), "6mo")
            if history is not None and not history.empty:
                fig = go.Figure(data=go.Scatter(
                    x=history.index,
                    y=history['Close'],
                    mode='lines',
                    name='Close Price',
                    line=dict(color='#1f77b4', width=2)
                ))
                fig.update_layout(
                    title=f"{symbol.upper()} - 6 Month Price History",
                    xaxis_title="Date",
                    yaxis_title="Price ($)",
                    height=400,
                    showlegend=False
                )
                st.plotly_chart(fig, use_container_width=True)
            
            # Store symbol in session state for other pages
            st.session_state.current_symbol = symbol.upper()
            
        else:
            st.error(f"Could not fetch data for {symbol.upper()}. Please check the symbol and try again.")
            
    except Exception as e:
        st.error(f"Error fetching stock data: {str(e)}")

# Recent market overview
st.header("Market Overview")
try:
    # Get data for major indices
    indices = {
        "S&P 500": "^GSPC",
        "NASDAQ": "^IXIC",
        "Dow Jones": "^DJI"
    }
    
    cols = st.columns(len(indices))
    for i, (name, ticker) in enumerate(indices.items()):
        try:
            index_data = yf.Ticker(ticker)
            info = index_data.info
            hist = index_data.history(period="2d")
            
            if not hist.empty and len(hist) >= 2:
                current_price = hist['Close'].iloc[-1]
                prev_price = hist['Close'].iloc[-2]
                change_pct = ((current_price - prev_price) / prev_price) * 100
                
                with cols[i]:
                    st.metric(
                        name,
                        f"{current_price:,.2f}",
                        f"{change_pct:+.2f}%"
                    )
        except:
            with cols[i]:
                st.metric(name, "N/A", "N/A")
                
except Exception as e:
    st.error(f"Could not fetch market data: {str(e)}")

# Footer
st.markdown("---")
st.markdown("💡 **Tip:** Use the sidebar to navigate to specific analysis tools and get detailed insights from our AI agent!")
