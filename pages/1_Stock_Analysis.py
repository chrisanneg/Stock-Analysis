import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import pandas as pd
from utils.stock_data import get_stock_info, get_stock_history, get_financial_statements, get_earnings_calendar
from utils.financial_ratios import calculate_all_ratios
from utils.ai_agent import get_stock_recommendation, get_risk_assessment

st.set_page_config(page_title="Stock Analysis", page_icon="📊", layout="wide")

st.title("📊 Comprehensive Stock Analysis")

# Stock input section
col1, col2, col3 = st.columns([2, 1, 1])
with col1:
    symbol = st.text_input("Enter Stock Symbol", value=st.session_state.get('current_symbol', 'AAPL'))
with col2:
    period = st.selectbox("Time Period", ["1mo", "3mo", "6mo", "1y", "2y", "5y"], index=3)
with col3:
    if st.button("Analyze", type="primary"):
        st.session_state.current_symbol = symbol.upper()
        st.rerun()

if symbol:
    symbol = symbol.upper()
    
    # Fetch all data
    with st.spinner("Fetching comprehensive stock data..."):
        stock_info = get_stock_info(symbol)
        history = get_stock_history(symbol, period)
        financial_statements = get_financial_statements(symbol)
        earnings_data = get_earnings_calendar(symbol)
    
    if stock_info and 'error' not in stock_info:
        # Company Header
        st.header(f"{stock_info.get('longName', symbol)} ({symbol})")
        
        # Key metrics row
        col1, col2, col3, col4, col5, col6 = st.columns(6)
        
        with col1:
            current_price = stock_info.get('currentPrice', 0)
            change_pct = stock_info.get('regularMarketChangePercent', 0)
            st.metric(
                "Current Price", 
                f"${current_price:.2f}",
                f"{change_pct:.2f}%" if change_pct else None,
                delta_color="normal"
            )
        
        with col2:
            market_cap = stock_info.get('marketCap', 0)
            st.metric("Market Cap", f"${market_cap/1e9:.2f}B" if market_cap else "N/A")
        
        with col3:
            pe_ratio = stock_info.get('trailingPE')
            st.metric("P/E Ratio", f"{pe_ratio:.2f}" if pe_ratio else "N/A")
        
        with col4:
            roe = stock_info.get('returnOnEquity')
            st.metric("ROE", f"{roe*100:.1f}%" if roe else "N/A")
        
        with col5:
            profit_margin = stock_info.get('profitMargins')
            st.metric("Profit Margin", f"{profit_margin*100:.1f}%" if profit_margin else "N/A")
        
        with col6:
            beta = stock_info.get('beta')
            st.metric("Beta", f"{beta:.2f}" if beta else "N/A")
        
        # Stock chart
        if history is not None and not history.empty:
            st.subheader(f"{symbol} Price Chart - {period}")
            
            fig = go.Figure()
            
            # Add price line
            fig.add_trace(go.Scatter(
                x=history.index,
                y=history['Close'],
                mode='lines',
                name='Close Price',
                line=dict(color='#1f77b4', width=2)
            ))
            
            # Add volume on secondary y-axis
            fig.add_trace(go.Scatter(
                x=history.index,
                y=history['Volume'],
                mode='lines',
                name='Volume',
                yaxis='y2',
                line=dict(color='lightgray', width=1),
                opacity=0.3
            ))
            
            fig.update_layout(
                title=f"{symbol} Stock Price and Volume",
                xaxis_title="Date",
                yaxis_title="Price ($)",
                yaxis2=dict(
                    title="Volume",
                    overlaying='y',
                    side='right',
                    showgrid=False
                ),
                height=500,
                hovermode='x unified'
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        # Two column layout for detailed analysis
        col1, col2 = st.columns(2)
        
        with col1:
            # Company Information
            st.subheader("Company Information")
            info_data = {
                "Sector": stock_info.get('sector', 'N/A'),
                "Industry": stock_info.get('industry', 'N/A'),
                "Country": stock_info.get('country', 'N/A'),
                "Website": stock_info.get('website', 'N/A'),
                "Full Time Employees": f"{stock_info.get('fullTimeEmployees', 0):,}" if stock_info.get('fullTimeEmployees') else "N/A",
                "Business Summary": stock_info.get('longBusinessSummary', 'No description available')[:300] + "..." if stock_info.get('longBusinessSummary') else "N/A"
            }
            
            for key, value in info_data.items():
                if key == "Business Summary":
                    st.write(f"**{key}:** {value}")
                else:
                    st.write(f"**{key}:** {value}")
        
        with col2:
            # Financial Summary
            st.subheader("Financial Summary")
            
            financial_data = {
                "Total Revenue": f"${stock_info.get('totalRevenue', 0)/1e9:.2f}B" if stock_info.get('totalRevenue') else "N/A",
                "Total Cash": f"${stock_info.get('totalCash', 0)/1e9:.2f}B" if stock_info.get('totalCash') else "N/A",
                "Total Debt": f"${stock_info.get('totalDebt', 0)/1e9:.2f}B" if stock_info.get('totalDebt') else "N/A",
                "Free Cash Flow": f"${stock_info.get('freeCashflow', 0)/1e9:.2f}B" if stock_info.get('freeCashflow') else "N/A",
                "Operating Cash Flow": f"${stock_info.get('operatingCashflow', 0)/1e9:.2f}B" if stock_info.get('operatingCashflow') else "N/A",
                "Revenue Growth": f"{stock_info.get('revenueGrowth', 0)*100:.1f}%" if stock_info.get('revenueGrowth') else "N/A",
                "Earnings Growth": f"{stock_info.get('earningsGrowth', 0)*100:.1f}%" if stock_info.get('earningsGrowth') else "N/A"
            }
            
            for key, value in financial_data.items():
                st.write(f"**{key}:** {value}")
        
        # Quarterly Earnings
        if earnings_data and earnings_data.get('quarterly_earnings') is not None:
            st.subheader("Quarterly Earnings Trend")
            
            quarterly_earnings = earnings_data['quarterly_earnings']
            if not quarterly_earnings.empty:
                # Create earnings chart
                fig = go.Figure()
                
                fig.add_trace(go.Bar(
                    x=quarterly_earnings.index,
                    y=quarterly_earnings['Revenue']/1e9,
                    name='Revenue ($B)',
                    marker_color='lightblue'
                ))
                
                fig.add_trace(go.Bar(
                    x=quarterly_earnings.index,
                    y=quarterly_earnings['Earnings']/1e9,
                    name='Earnings ($B)',
                    marker_color='darkblue'
                ))
                
                fig.update_layout(
                    title="Quarterly Revenue and Earnings",
                    xaxis_title="Quarter",
                    yaxis_title="Amount (Billions $)",
                    barmode='group',
                    height=400
                )
                
                st.plotly_chart(fig, use_container_width=True)
        
        # AI-Powered Analysis
        st.subheader("🤖 AI-Powered Analysis")
        
        # Calculate financial ratios for AI analysis
        ratios = calculate_all_ratios(stock_info, financial_statements)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Investment Recommendation:**")
            if st.button("Get AI Recommendation", key="recommendation"):
                with st.spinner("Generating AI recommendation..."):
                    recommendation = get_stock_recommendation(symbol, stock_info, ratios, {})
                    st.write(recommendation)
        
        with col2:
            st.write("**Risk Assessment:**")
            if st.button("Get Risk Analysis", key="risk"):
                with st.spinner("Analyzing risk factors..."):
                    risk_data = get_risk_assessment(symbol, stock_info, ratios)
                    if 'error' not in risk_data:
                        st.write(f"**Risk Score:** {risk_data.get('risk_score', 'N/A')}/10")
                        st.write(f"**Risk Level:** {risk_data.get('risk_level', 'N/A')}")
                        
                        if risk_data.get('top_risks'):
                            st.write("**Top Risk Factors:**")
                            for risk in risk_data['top_risks'][:3]:
                                st.write(f"• {risk}")
                    else:
                        st.error(risk_data['error'])
        
        # Technical Indicators
        if history is not None and not history.empty:
            st.subheader("Technical Analysis")
            
            # Calculate technical indicators
            history['SMA_20'] = history['Close'].rolling(window=20).mean()
            history['SMA_50'] = history['Close'].rolling(window=50).mean()
            
            # Calculate RSI
            def calculate_rsi(prices, window=14):
                """Calculate RSI indicator"""
                delta = prices.diff()
                gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
                loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
                rs = gain / loss
                rsi = 100 - (100 / (1 + rs))
                return rsi
            
            history['RSI'] = calculate_rsi(history['Close'])
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Moving averages chart
                fig = go.Figure()
                fig.add_trace(go.Scatter(x=history.index, y=history['Close'], name='Close', line=dict(color='blue')))
                fig.add_trace(go.Scatter(x=history.index, y=history['SMA_20'], name='SMA 20', line=dict(color='orange')))
                fig.add_trace(go.Scatter(x=history.index, y=history['SMA_50'], name='SMA 50', line=dict(color='red')))
                
                fig.update_layout(title="Price with Moving Averages", height=300)
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # RSI chart
                fig = go.Figure()
                fig.add_trace(go.Scatter(x=history.index, y=history['RSI'], name='RSI', line=dict(color='purple')))
                fig.add_hline(y=70, line_dash="dash", line_color="red", annotation_text="Overbought (70)")
                fig.add_hline(y=30, line_dash="dash", line_color="green", annotation_text="Oversold (30)")
                
                fig.update_layout(title="RSI (14-day)", yaxis=dict(range=[0, 100]), height=300)
                st.plotly_chart(fig, use_container_width=True)
        
    else:
        st.error(f"Could not fetch data for {symbol}. Please check the symbol and try again.")


