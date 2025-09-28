import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import numpy as np
from datetime import datetime, timedelta
from utils.stock_data import get_stock_info, get_financial_statements
from utils.ai_agent import analyze_earnings_with_ai, get_stock_recommendation

st.set_page_config(page_title="Balance Sheet Analysis", page_icon="📊", layout="wide")

st.title("📊 Balance Sheet Deep Dive Analysis")
st.markdown("Comprehensive analysis of company's financial position, assets, liabilities, and equity structure.")

# Stock input
col1, col2 = st.columns([2, 1])
with col1:
    symbol = st.text_input("Enter Stock Symbol", value=st.session_state.get('current_symbol', 'AAPL'))
with col2:
    if st.button("Analyze Balance Sheet", type="primary"):
        st.session_state.current_symbol = symbol.upper()
        st.rerun()

if symbol:
    symbol = symbol.upper()
    
    # Fetch data
    with st.spinner("Fetching comprehensive financial statements..."):
        stock_info = get_stock_info(symbol)
        financial_statements = get_financial_statements(symbol)
    
    if stock_info and 'error' not in stock_info and financial_statements:
        # Company header
        st.header(f"{stock_info.get('longName', symbol)} ({symbol}) - Balance Sheet Analysis")
        
        # Quick overview metrics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Assets", f"${stock_info.get('totalAssets', 0)/1e9:.2f}B" if stock_info.get('totalAssets') else "N/A")
        with col2:
            st.metric("Total Debt", f"${stock_info.get('totalDebt', 0)/1e9:.2f}B" if stock_info.get('totalDebt') else "N/A")
        with col3:
            st.metric("Total Cash", f"${stock_info.get('totalCash', 0)/1e9:.2f}B" if stock_info.get('totalCash') else "N/A")
        with col4:
            book_value = stock_info.get('bookValue')
            st.metric("Book Value per Share", f"${book_value:.2f}" if book_value else "N/A")
        
        # Get balance sheet data
        balance_sheet = financial_statements.get('balance_sheet')
        quarterly_balance = financial_statements.get('quarterly_balance')
        
        if balance_sheet is not None and not balance_sheet.empty:
            # Main balance sheet analysis
            st.subheader("📈 Balance Sheet Overview")
            
            # Get latest data
            latest_data = balance_sheet.iloc[:, 0]  # Most recent year
            
            # Assets breakdown
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("🏦 Assets Composition")
                
                # Calculate major asset categories
                total_assets = latest_data.get('Total Assets', 0)
                current_assets = latest_data.get('Current Assets', 0)
                non_current_assets = total_assets - current_assets if total_assets and current_assets else 0
                
                if total_assets > 0:
                    # Assets pie chart
                    asset_categories = []
                    asset_values = []
                    
                    # Break down current assets
                    cash = latest_data.get('Cash And Cash Equivalents', 0)
                    receivables = latest_data.get('Accounts Receivable', 0)
                    inventory = latest_data.get('Inventory', 0)
                    other_current = current_assets - cash - receivables - inventory if current_assets else 0
                    
                    if cash > 0:
                        asset_categories.append('Cash & Equivalents')
                        asset_values.append(cash)
                    if receivables > 0:
                        asset_categories.append('Accounts Receivable')
                        asset_values.append(receivables)
                    if inventory > 0:
                        asset_categories.append('Inventory')
                        asset_values.append(inventory)
                    if other_current > 0:
                        asset_categories.append('Other Current Assets')
                        asset_values.append(other_current)
                    if non_current_assets > 0:
                        asset_categories.append('Non-Current Assets')
                        asset_values.append(non_current_assets)
                    
                    if asset_categories:
                        fig = go.Figure(data=go.Pie(
                            labels=asset_categories,
                            values=asset_values,
                            hole=0.3
                        ))
                        fig.update_layout(title="Assets Breakdown", height=400)
                        st.plotly_chart(fig, use_container_width=True)
                    
                    # Assets details
                    st.write("**Asset Details:**")
                    st.write(f"• Cash & Cash Equivalents: ${cash/1e9:.2f}B ({cash/total_assets*100:.1f}%)")
                    st.write(f"• Accounts Receivable: ${receivables/1e9:.2f}B ({receivables/total_assets*100:.1f}%)")
                    if inventory > 0:
                        st.write(f"• Inventory: ${inventory/1e9:.2f}B ({inventory/total_assets*100:.1f}%)")
                    st.write(f"• Non-Current Assets: ${non_current_assets/1e9:.2f}B ({non_current_assets/total_assets*100:.1f}%)")
            
            with col2:
                st.subheader("💳 Liabilities & Equity")
                
                # Calculate major liability categories
                total_liabilities = latest_data.get('Total Liabilities Net Minority Interest', 0)
                current_liabilities = latest_data.get('Current Liabilities', 0)
                non_current_liabilities = total_liabilities - current_liabilities if total_liabilities and current_liabilities else 0
                total_equity = latest_data.get('Total Equity Gross Minority Interest', 0)
                
                if total_assets > 0:
                    # Liabilities and equity pie chart
                    liability_categories = []
                    liability_values = []
                    
                    if current_liabilities > 0:
                        liability_categories.append('Current Liabilities')
                        liability_values.append(current_liabilities)
                    if non_current_liabilities > 0:
                        liability_categories.append('Non-Current Liabilities')
                        liability_values.append(non_current_liabilities)
                    if total_equity > 0:
                        liability_categories.append('Total Equity')
                        liability_values.append(total_equity)
                    
                    if liability_categories:
                        fig = go.Figure(data=go.Pie(
                            labels=liability_categories,
                            values=liability_values,
                            hole=0.3,
                            marker=dict(colors=['red', 'orange', 'green'])
                        ))
                        fig.update_layout(title="Liabilities & Equity", height=400)
                        st.plotly_chart(fig, use_container_width=True)
                    
                    # Liability details
                    st.write("**Liability & Equity Details:**")
                    st.write(f"• Current Liabilities: ${current_liabilities/1e9:.2f}B ({current_liabilities/total_assets*100:.1f}%)")
                    st.write(f"• Non-Current Liabilities: ${non_current_liabilities/1e9:.2f}B ({non_current_liabilities/total_assets*100:.1f}%)")
                    st.write(f"• Total Equity: ${total_equity/1e9:.2f}B ({total_equity/total_assets*100:.1f}%)")
            
            # Historical trends
            st.subheader("📊 Historical Balance Sheet Trends")
            
            if len(balance_sheet.columns) > 1:
                # Create trends for key metrics
                years = [col.strftime('%Y') if hasattr(col, 'strftime') else str(col) for col in balance_sheet.columns]
                
                # Key metrics over time
                metrics_to_plot = [
                    'Total Assets',
                    'Total Liabilities Net Minority Interest',
                    'Total Equity Gross Minority Interest',
                    'Cash And Cash Equivalents',
                    'Total Debt'
                ]
                
                fig = go.Figure()
                
                for metric in metrics_to_plot:
                    if metric in balance_sheet.index:
                        values = [balance_sheet.loc[metric, col]/1e9 for col in balance_sheet.columns]
                        fig.add_trace(go.Scatter(
                            x=years,
                            y=values,
                            mode='lines+markers',
                            name=metric.replace('Total ', '').replace('Net Minority Interest', '').replace('Gross Minority Interest', ''),
                            line=dict(width=3)
                        ))
                
                fig.update_layout(
                    title="Balance Sheet Trends (Billions $)",
                    xaxis_title="Year",
                    yaxis_title="Amount (Billions $)",
                    height=500,
                    hovermode='x unified'
                )
                st.plotly_chart(fig, use_container_width=True)
            
            # Quarterly trends if available
            if quarterly_balance is not None and not quarterly_balance.empty:
                st.subheader("📅 Quarterly Balance Sheet Trends")
                
                quarters = [col.strftime('%Y-Q%q') if hasattr(col, 'strftime') else str(col) for col in quarterly_balance.columns]
                
                fig = go.Figure()
                
                key_quarterly_metrics = ['Total Assets', 'Total Debt', 'Cash And Cash Equivalents', 'Total Equity Gross Minority Interest']
                
                for metric in key_quarterly_metrics:
                    if metric in quarterly_balance.index:
                        values = [quarterly_balance.loc[metric, col]/1e9 if pd.notna(quarterly_balance.loc[metric, col]) else 0 for col in quarterly_balance.columns]
                        fig.add_trace(go.Scatter(
                            x=quarters,
                            y=values,
                            mode='lines+markers',
                            name=metric.replace('Total ', '').replace('Gross Minority Interest', ''),
                            line=dict(width=2)
                        ))
                
                fig.update_layout(
                    title="Quarterly Balance Sheet Trends (Billions $)",
                    xaxis_title="Quarter",
                    yaxis_title="Amount (Billions $)",
                    height=400
                )
                st.plotly_chart(fig, use_container_width=True)
            
            # Detailed balance sheet table
            st.subheader("📋 Detailed Balance Sheet")
            
            # Format balance sheet for display
            display_balance_sheet = balance_sheet.copy()
            
            # Convert to billions and format
            for col in display_balance_sheet.columns:
                display_balance_sheet[col] = display_balance_sheet[col].apply(
                    lambda x: f"${x/1e9:.2f}B" if pd.notna(x) and x != 0 else "—"
                )
            
            # Rename columns to years
            display_balance_sheet.columns = [col.strftime('%Y') if hasattr(col, 'strftime') else str(col) for col in display_balance_sheet.columns]
            
            # Filter for key items
            key_items = [
                'Total Assets',
                'Current Assets',
                'Cash And Cash Equivalents',
                'Accounts Receivable',
                'Inventory',
                'Total Liabilities Net Minority Interest',
                'Current Liabilities',
                'Total Debt',
                'Total Equity Gross Minority Interest',
                'Retained Earnings',
                'Common Stock'
            ]
            
            available_items = [item for item in key_items if item in display_balance_sheet.index]
            
            if available_items:
                st.dataframe(
                    display_balance_sheet.loc[available_items],
                    use_container_width=True,
                    height=600
                )
            else:
                st.dataframe(display_balance_sheet, use_container_width=True, height=600)
            
            # Financial health indicators
            st.subheader("🩺 Financial Health Indicators")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.write("**Liquidity Analysis:**")
                
                # Current ratio
                current_ratio = current_assets / current_liabilities if current_liabilities > 0 else 0
                if current_ratio >= 1.5:
                    st.success(f"Current Ratio: {current_ratio:.2f} (Strong)")
                elif current_ratio >= 1.0:
                    st.warning(f"Current Ratio: {current_ratio:.2f} (Adequate)")
                else:
                    st.error(f"Current Ratio: {current_ratio:.2f} (Weak)")
                
                # Quick ratio (excluding inventory)
                quick_assets = current_assets - inventory if inventory else current_assets
                quick_ratio = quick_assets / current_liabilities if current_liabilities > 0 else 0
                st.write(f"Quick Ratio: {quick_ratio:.2f}")
                
                # Cash ratio
                cash_ratio = cash / current_liabilities if current_liabilities > 0 else 0
                st.write(f"Cash Ratio: {cash_ratio:.2f}")
            
            with col2:
                st.write("**Leverage Analysis:**")
                
                # Debt-to-equity ratio
                total_debt = latest_data.get('Total Debt', 0)
                debt_to_equity = total_debt / total_equity if total_equity > 0 else 0
                
                if debt_to_equity <= 0.3:
                    st.success(f"Debt-to-Equity: {debt_to_equity:.2f} (Conservative)")
                elif debt_to_equity <= 0.7:
                    st.warning(f"Debt-to-Equity: {debt_to_equity:.2f} (Moderate)")
                else:
                    st.error(f"Debt-to-Equity: {debt_to_equity:.2f} (High Risk)")
                
                # Debt-to-assets ratio
                debt_to_assets = total_debt / total_assets if total_assets > 0 else 0
                st.write(f"Debt-to-Assets: {debt_to_assets:.2f}")
                
                # Equity multiplier
                equity_multiplier = total_assets / total_equity if total_equity > 0 else 0
                st.write(f"Equity Multiplier: {equity_multiplier:.2f}")
            
            with col3:
                st.write("**Efficiency Analysis:**")
                
                # Asset turnover (need revenue)
                revenue = stock_info.get('totalRevenue', 0)
                asset_turnover = revenue / total_assets if total_assets > 0 else 0
                st.write(f"Asset Turnover: {asset_turnover:.2f}")
                
                # Working capital
                working_capital = current_assets - current_liabilities
                st.write(f"Working Capital: ${working_capital/1e9:.2f}B")
                
                # Book value per share
                shares_outstanding = stock_info.get('sharesOutstanding', 1)
                book_value_per_share = total_equity / shares_outstanding if shares_outstanding > 0 else 0
                st.write(f"Book Value/Share: ${book_value_per_share:.2f}")
            
            # AI-powered insights
            st.subheader("🤖 AI Balance Sheet Analysis")
            
            if st.button("Get AI Balance Sheet Insights", key="balance_sheet_ai"):
                with st.spinner("Analyzing balance sheet with AI..."):
                    
                    # Prepare balance sheet context for AI
                    balance_sheet_context = f"""
                    Balance Sheet Analysis for {symbol}:
                    
                    Key Metrics:
                    - Total Assets: ${total_assets/1e9:.2f}B
                    - Total Liabilities: ${total_liabilities/1e9:.2f}B
                    - Total Equity: ${total_equity/1e9:.2f}B
                    - Cash and Cash Equivalents: ${cash/1e9:.2f}B
                    - Total Debt: ${total_debt/1e9:.2f}B
                    - Current Ratio: {current_ratio:.2f}
                    - Debt-to-Equity: {debt_to_equity:.2f}
                    - Working Capital: ${working_capital/1e9:.2f}B
                    
                    Please provide insights on:
                    1. Financial strength and stability
                    2. Liquidity position
                    3. Capital structure efficiency
                    4. Potential red flags or strengths
                    5. Comparison to industry standards
                    """
                    
                    # Get AI analysis
                    ai_analysis = get_stock_recommendation(symbol, stock_info, {}, {}, balance_sheet_context)
                    st.write(ai_analysis)
            
            # Key ratios summary
            st.subheader("📊 Key Balance Sheet Ratios Summary")
            
            ratios_df = pd.DataFrame({
                'Ratio': [
                    'Current Ratio',
                    'Quick Ratio',
                    'Cash Ratio',
                    'Debt-to-Equity',
                    'Debt-to-Assets',
                    'Equity Multiplier',
                    'Asset Turnover',
                    'Working Capital (B$)'
                ],
                'Value': [
                    f"{current_ratio:.2f}",
                    f"{quick_ratio:.2f}",
                    f"{cash_ratio:.2f}",
                    f"{debt_to_equity:.2f}",
                    f"{debt_to_assets:.2f}",
                    f"{equity_multiplier:.2f}",
                    f"{asset_turnover:.2f}",
                    f"{working_capital/1e9:.2f}"
                ],
                'Interpretation': [
                    'Strong' if current_ratio >= 1.5 else 'Adequate' if current_ratio >= 1.0 else 'Weak',
                    'Good' if quick_ratio >= 1.0 else 'Needs attention',
                    'Adequate' if cash_ratio >= 0.2 else 'Low',
                    'Conservative' if debt_to_equity <= 0.3 else 'Moderate' if debt_to_equity <= 0.7 else 'High',
                    'Low' if debt_to_assets <= 0.4 else 'High',
                    'Efficient' if equity_multiplier <= 3 else 'Highly leveraged',
                    'Efficient' if asset_turnover >= 1 else 'Needs improvement',
                    'Positive' if working_capital > 0 else 'Negative'
                ]
            })
            
            st.dataframe(ratios_df, use_container_width=True, hide_index=True)
            
        else:
            st.error("Balance sheet data not available for this stock.")
    
    else:
        st.error(f"Could not fetch financial data for {symbol}. Please check the symbol and try again.")

# Educational content
with st.expander("📚 Understanding Balance Sheets"):
    st.markdown("""
    **Balance Sheet Fundamentals:**
    
    **Assets = Liabilities + Equity** (Accounting Equation)
    
    **Assets:**
    - **Current Assets**: Cash, receivables, inventory (convertible to cash within 1 year)
    - **Non-Current Assets**: Property, equipment, intangible assets (long-term investments)
    
    **Liabilities:**
    - **Current Liabilities**: Debts due within 1 year
    - **Non-Current Liabilities**: Long-term debts and obligations
    
    **Equity:**
    - **Shareholder Equity**: Owner's claim on assets after liabilities
    - **Retained Earnings**: Accumulated profits kept in the business
    
    **Key Ratios:**
    - **Current Ratio**: Current Assets ÷ Current Liabilities (>1.5 is good)
    - **Quick Ratio**: (Current Assets - Inventory) ÷ Current Liabilities (>1.0 is good)
    - **Debt-to-Equity**: Total Debt ÷ Total Equity (<0.5 is conservative)
    - **Working Capital**: Current Assets - Current Liabilities (should be positive)
    
    **What to Look For:**
    - Strong cash position for operational flexibility
    - Reasonable debt levels compared to equity
    - Adequate liquidity to meet short-term obligations
    - Efficient asset utilization
    - Growing equity over time
    """)

# Additional analysis tips
with st.expander("💡 Balance Sheet Analysis Tips"):
    st.markdown("""
    **Red Flags to Watch:**
    - Declining cash position over time
    - High debt-to-equity ratios (>1.0)
    - Negative working capital
    - Current ratio below 1.0
    - Large amounts of goodwill or intangible assets
    
    **Positive Indicators:**
    - Strong cash and cash equivalents
    - Low debt levels
    - Growing retained earnings
    - Efficient asset turnover
    - Consistent balance sheet growth
    
    **Industry Considerations:**
    - Capital-intensive industries typically have higher asset bases
    - Tech companies often have lower physical assets but higher intangibles
    - Retail companies need to manage inventory levels carefully
    - Financial companies have different balance sheet structures
    
    **Comparative Analysis:**
    - Compare ratios with industry peers
    - Look at trends over multiple years
    - Consider seasonal variations
    - Analyze the quality of assets (e.g., cash vs. goodwill)
    """)

