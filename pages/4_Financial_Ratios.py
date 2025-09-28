import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from utils.stock_data import get_stock_info, get_financial_statements
from utils.financial_ratios import calculate_all_ratios, get_ratio_interpretation, format_ratio_value

st.set_page_config(page_title="Financial Ratios", page_icon="🧮", layout="wide")

st.title("🧮 Comprehensive Financial Ratios Analysis")
st.markdown("Deep dive into financial ratios to understand company performance, valuation, and financial health.")

# Stock input
col1, col2 = st.columns([2, 1])
with col1:
    symbol = st.text_input("Enter Stock Symbol", value=st.session_state.get('current_symbol', 'AAPL'))
with col2:
    if st.button("Calculate Ratios", type="primary"):
        st.session_state.current_symbol = symbol.upper()
        st.rerun()

if symbol:
    symbol = symbol.upper()
    
    # Fetch data
    with st.spinner("Fetching financial data and calculating ratios..."):
        stock_info = get_stock_info(symbol)
        financial_statements = get_financial_statements(symbol)
        
    if stock_info and 'error' not in stock_info:
        # Calculate all ratios
        ratios = calculate_all_ratios(stock_info, financial_statements)
        
        # Company header
        st.header(f"{stock_info.get('longName', symbol)} ({symbol}) - Financial Ratios")
        
        # Quick metrics overview
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Current Price", f"${stock_info.get('currentPrice', 0):.2f}")
        with col2:
            st.metric("Market Cap", f"${stock_info.get('marketCap', 0)/1e9:.2f}B" if stock_info.get('marketCap') else "N/A")
        with col3:
            st.metric("Sector", stock_info.get('sector', 'N/A'))
        with col4:
            st.metric("Industry", stock_info.get('industry', 'N/A'))
        
        # Ratio categories in tabs
        tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(["📊 Valuation", "💰 Profitability", "💧 Liquidity", "⚖️ Leverage", "🔄 Efficiency", "📈 Growth"])
        
        with tab1:
            st.subheader("Valuation Ratios")
            st.markdown("*These ratios help determine if a stock is fairly valued, overvalued, or undervalued.*")
            
            valuation_ratios = ratios.get('valuation', {})
            
            if valuation_ratios:
                # Create columns for ratio display
                for i, (ratio_name, ratio_data) in enumerate(valuation_ratios.items()):
                    if i % 2 == 0:
                        col1, col2 = st.columns(2)
                    
                    with col1 if i % 2 == 0 else col2:
                        if ratio_data['value'] is not None:
                            interpretation = get_ratio_interpretation(ratio_name, ratio_data['value'])
                            
                            # Color code based on interpretation
                            if interpretation['color'] == 'green':
                                st.success(f"**{ratio_name.replace('_', ' ')}:** {format_ratio_value(ratio_data['value'])}")
                            elif interpretation['color'] == 'yellow':
                                st.warning(f"**{ratio_name.replace('_', ' ')}:** {format_ratio_value(ratio_data['value'])}")
                            elif interpretation['color'] == 'red':
                                st.error(f"**{ratio_name.replace('_', ' ')}:** {format_ratio_value(ratio_data['value'])}")
                            else:
                                st.info(f"**{ratio_name.replace('_', ' ')}:** {format_ratio_value(ratio_data['value'])}")
                            
                            st.caption(ratio_data['description'])
                            st.caption(f"💡 {ratio_data['benchmark']}")
                        else:
                            st.write(f"**{ratio_name.replace('_', ' ')}:** N/A")
                            st.caption(ratio_data['description'])
                
                # Valuation summary chart
                st.subheader("Valuation Metrics Visualization")
                
                # Create comparison with industry benchmarks
                ratios_for_chart = []
                values = []
                benchmarks = []
                
                benchmark_values = {
                    'PE_Ratio': 20,
                    'Forward_PE': 18,
                    'PB_Ratio': 3,
                    'PS_Ratio': 5
                }
                
                for ratio_name, ratio_data in valuation_ratios.items():
                    if ratio_data['value'] is not None and ratio_name in benchmark_values:
                        ratios_for_chart.append(ratio_name.replace('_', ' '))
                        values.append(ratio_data['value'])
                        benchmarks.append(benchmark_values[ratio_name])
                
                if ratios_for_chart:
                    fig = go.Figure()
                    fig.add_trace(go.Bar(name=symbol, x=ratios_for_chart, y=values, marker_color='blue'))
                    fig.add_trace(go.Bar(name='Typical Range', x=ratios_for_chart, y=benchmarks, marker_color='lightgray', opacity=0.6))
                    
                    fig.update_layout(
                        title="Valuation Ratios vs Typical Ranges",
                        barmode='group',
                        height=400
                    )
                    st.plotly_chart(fig, use_container_width=True)
            else:
                st.warning("No valuation ratios available for this stock.")
        
        with tab2:
            st.subheader("Profitability Ratios")
            st.markdown("*These ratios measure how efficiently a company generates profit from its operations.*")
            
            profitability_ratios = ratios.get('profitability', {})
            
            if profitability_ratios:
                # Display ratios
                for i, (ratio_name, ratio_data) in enumerate(profitability_ratios.items()):
                    if i % 2 == 0:
                        col1, col2 = st.columns(2)
                    
                    with col1 if i % 2 == 0 else col2:
                        if ratio_data['value'] is not None:
                            value = ratio_data['value']
                            if ratio_name in ['ROE', 'ROA']:
                                # Convert to percentage for ROE and ROA
                                value = value * 100 if isinstance(value, float) and value < 1 else value
                                display_value = f"{value:.1f}%"
                            elif 'Margin' in ratio_name:
                                # Convert margins to percentage
                                value = value * 100 if isinstance(value, float) and value < 1 else value
                                display_value = f"{value:.1f}%"
                            else:
                                display_value = format_ratio_value(value)
                            
                            # Color code based on performance
                            if ratio_name == 'ROE' and value > 15:
                                st.success(f"**{ratio_name}:** {display_value}")
                            elif ratio_name == 'ROA' and value > 5:
                                st.success(f"**{ratio_name}:** {display_value}")
                            elif 'Margin' in ratio_name and value > 10:
                                st.success(f"**{ratio_name.replace('_', ' ')}:** {display_value}")
                            else:
                                st.info(f"**{ratio_name.replace('_', ' ')}:** {display_value}")
                            
                            st.caption(ratio_data['description'])
                            st.caption(f"💡 {ratio_data['benchmark']}")
                        else:
                            st.write(f"**{ratio_name.replace('_', ' ')}:** N/A")
                            st.caption(ratio_data['description'])
                
                # Profitability trend chart
                st.subheader("Profitability Metrics")
                
                profit_metrics = []
                profit_values = []
                
                for ratio_name, ratio_data in profitability_ratios.items():
                    if ratio_data['value'] is not None:
                        profit_metrics.append(ratio_name.replace('_', ' '))
                        value = ratio_data['value']
                        if isinstance(value, float) and value < 1:
                            value = value * 100  # Convert to percentage
                        profit_values.append(value)
                
                if profit_metrics:
                    fig = go.Figure(go.Bar(
                        x=profit_metrics,
                        y=profit_values,
                        marker_color=['green' if v > 15 else 'orange' if v > 5 else 'red' for v in profit_values]
                    ))
                    
                    fig.update_layout(
                        title="Profitability Metrics (%)",
                        yaxis_title="Percentage (%)",
                        height=400
                    )
                    st.plotly_chart(fig, use_container_width=True)
            else:
                st.warning("No profitability ratios available for this stock.")
        
        with tab3:
            st.subheader("Liquidity Ratios")
            st.markdown("*These ratios measure a company's ability to pay short-term obligations.*")
            
            liquidity_ratios = ratios.get('liquidity', {})
            
            if liquidity_ratios:
                for ratio_name, ratio_data in liquidity_ratios.items():
                    if ratio_data['value'] is not None:
                        value = ratio_data['value']
                        
                        # Color code based on liquidity strength
                        if ratio_name == 'Current_Ratio':
                            if value >= 1.5:
                                st.success(f"**{ratio_name.replace('_', ' ')}:** {format_ratio_value(value)}")
                            elif value >= 1.0:
                                st.warning(f"**{ratio_name.replace('_', ' ')}:** {format_ratio_value(value)}")
                            else:
                                st.error(f"**{ratio_name.replace('_', ' ')}:** {format_ratio_value(value)}")
                        else:
                            st.info(f"**{ratio_name.replace('_', ' ')}:** {format_ratio_value(value)}")
                        
                        st.caption(ratio_data['description'])
                        st.caption(f"💡 {ratio_data['benchmark']}")
                    else:
                        st.write(f"**{ratio_name.replace('_', ' ')}:** N/A")
                        st.caption(ratio_data['description'])
                
                # Liquidity visualization
                st.subheader("Liquidity Analysis")
                
                liquidity_names = []
                liquidity_values = []
                
                for ratio_name, ratio_data in liquidity_ratios.items():
                    if ratio_data['value'] is not None:
                        liquidity_names.append(ratio_name.replace('_', ' '))
                        liquidity_values.append(ratio_data['value'])
                
                if liquidity_names:
                    fig = go.Figure()
                    
                    colors = []
                    for name, value in zip(liquidity_names, liquidity_values):
                        if 'Current' in name:
                            colors.append('green' if value >= 1.5 else 'orange' if value >= 1.0 else 'red')
                        else:
                            colors.append('blue')
                    
                    fig.add_trace(go.Bar(
                        x=liquidity_names,
                        y=liquidity_values,
                        marker_color=colors
                    ))
                    
                    fig.add_hline(y=1.0, line_dash="dash", line_color="red", 
                                annotation_text="Minimum Safe Level (1.0)")
                    
                    fig.update_layout(
                        title="Liquidity Ratios",
                        yaxis_title="Ratio Value",
                        height=400
                    )
                    st.plotly_chart(fig, use_container_width=True)
            else:
                st.warning("No liquidity ratios available - balance sheet data may be limited.")
        
        with tab4:
            st.subheader("Leverage/Debt Ratios")
            st.markdown("*These ratios measure financial leverage and debt management.*")
            
            leverage_ratios = ratios.get('leverage', {})
            
            if leverage_ratios:
                for ratio_name, ratio_data in leverage_ratios.items():
                    if ratio_data['value'] is not None:
                        value = ratio_data['value']
                        
                        # Color code based on debt levels
                        if ratio_name == 'Debt_to_Equity':
                            if value <= 0.3:
                                st.success(f"**{ratio_name.replace('_', ' ')}:** {format_ratio_value(value)}")
                            elif value <= 0.7:
                                st.warning(f"**{ratio_name.replace('_', ' ')}:** {format_ratio_value(value)}")
                            else:
                                st.error(f"**{ratio_name.replace('_', ' ')}:** {format_ratio_value(value)}")
                        else:
                            st.info(f"**{ratio_name.replace('_', ' ')}:** {format_ratio_value(value)}")
                        
                        st.caption(ratio_data['description'])
                        st.caption(f"💡 {ratio_data['benchmark']}")
                    else:
                        st.write(f"**{ratio_name.replace('_', ' ')}:** N/A")
                        st.caption(ratio_data['description'])
                
                # Leverage visualization
                st.subheader("Financial Leverage Analysis")
                
                if 'Debt_to_Equity' in leverage_ratios and leverage_ratios['Debt_to_Equity']['value'] is not None:
                    debt_equity = leverage_ratios['Debt_to_Equity']['value']
                    
                    # Pie chart showing debt vs equity
                    debt_portion = debt_equity / (1 + debt_equity)
                    equity_portion = 1 - debt_portion
                    
                    fig = go.Figure(data=go.Pie(
                        labels=['Equity', 'Debt'],
                        values=[equity_portion, debt_portion],
                        marker=dict(colors=['green', 'red'])
                    ))
                    
                    fig.update_layout(title="Capital Structure (Debt vs Equity)")
                    st.plotly_chart(fig, use_container_width=True)
            else:
                st.warning("No leverage ratios available - balance sheet data may be limited.")
        
        with tab5:
            st.subheader("Efficiency Ratios")
            st.markdown("*These ratios measure how efficiently a company uses its assets.*")
            
            efficiency_ratios = ratios.get('efficiency', {})
            
            if efficiency_ratios:
                for ratio_name, ratio_data in efficiency_ratios.items():
                    if ratio_data['value'] is not None:
                        st.info(f"**{ratio_name.replace('_', ' ')}:** {format_ratio_value(ratio_data['value'])}")
                        st.caption(ratio_data['description'])
                        st.caption(f"💡 {ratio_data['benchmark']}")
                    else:
                        st.write(f"**{ratio_name.replace('_', ' ')}:** N/A")
                        st.caption(ratio_data['description'])
            else:
                st.warning("No efficiency ratios available - limited financial statement data.")
        
        with tab6:
            st.subheader("Growth Ratios")
            st.markdown("*These ratios measure the company's growth trends.*")
            
            growth_ratios = ratios.get('growth', {})
            
            if growth_ratios:
                for ratio_name, ratio_data in growth_ratios.items():
                    if ratio_data['value'] is not None:
                        value = ratio_data['value']
                        
                        # Format growth rates
                        if 'Growth' in ratio_name and isinstance(value, float):
                            if value < 1:  # Convert decimal to percentage
                                value = value * 100
                            display_value = f"{value:.1f}%"
                        else:
                            display_value = format_ratio_value(value)
                        
                        # Color code based on growth
                        if isinstance(ratio_data['value'], (int, float)) and ratio_data['value'] > 0:
                            st.success(f"**{ratio_name.replace('_', ' ')}:** {display_value}")
                        elif isinstance(ratio_data['value'], (int, float)) and ratio_data['value'] < 0:
                            st.error(f"**{ratio_name.replace('_', ' ')}:** {display_value}")
                        else:
                            st.info(f"**{ratio_name.replace('_', ' ')}:** {display_value}")
                        
                        st.caption(ratio_data['description'])
                        st.caption(f"💡 {ratio_data['benchmark']}")
                    else:
                        st.write(f"**{ratio_name.replace('_', ' ')}:** N/A")
                        st.caption(ratio_data['description'])
            else:
                st.warning("No growth ratios available.")
        
        # Summary section
        st.header("📋 Financial Health Summary")
        
        # Create overall health score
        health_scores = []
        
        # Check key ratios for health assessment
        if ratios.get('profitability', {}).get('ROE', {}).get('value'):
            roe = ratios['profitability']['ROE']['value']
            if isinstance(roe, float) and roe < 1:
                roe *= 100
            if roe > 15:
                health_scores.append(('Profitability', 'Strong', 'green'))
            elif roe > 10:
                health_scores.append(('Profitability', 'Moderate', 'yellow'))
            else:
                health_scores.append(('Profitability', 'Weak', 'red'))
        
        if ratios.get('liquidity', {}).get('Current_Ratio', {}).get('value'):
            current_ratio = ratios['liquidity']['Current_Ratio']['value']
            if current_ratio >= 1.5:
                health_scores.append(('Liquidity', 'Strong', 'green'))
            elif current_ratio >= 1.0:
                health_scores.append(('Liquidity', 'Adequate', 'yellow'))
            else:
                health_scores.append(('Liquidity', 'Weak', 'red'))
        
        if ratios.get('leverage', {}).get('Debt_to_Equity', {}).get('value'):
            debt_equity = ratios['leverage']['Debt_to_Equity']['value']
            if debt_equity <= 0.3:
                health_scores.append(('Leverage', 'Conservative', 'green'))
            elif debt_equity <= 0.7:
                health_scores.append(('Leverage', 'Moderate', 'yellow'))
            else:
                health_scores.append(('Leverage', 'High Risk', 'red'))
        
        if health_scores:
            col1, col2, col3 = st.columns(len(health_scores))
            for i, (category, status, color) in enumerate(health_scores):
                with [col1, col2, col3][i]:
                    if color == 'green':
                        st.success(f"**{category}:** {status}")
                    elif color == 'yellow':
                        st.warning(f"**{category}:** {status}")
                    else:
                        st.error(f"**{category}:** {status}")
        
        # Key takeaways
        st.subheader("🎯 Key Takeaways")
        takeaways = []
        
        # Generate automatic insights
        if ratios.get('valuation', {}).get('PE_Ratio', {}).get('value'):
            pe = ratios['valuation']['PE_Ratio']['value']
            if pe < 15:
                takeaways.append(f"💎 P/E ratio of {pe:.1f} suggests potential undervaluation")
            elif pe > 30:
                takeaways.append(f"⚠️ High P/E ratio of {pe:.1f} indicates premium valuation")
        
        if ratios.get('profitability', {}).get('ROE', {}).get('value'):
            roe = ratios['profitability']['ROE']['value']
            if isinstance(roe, float) and roe < 1:
                roe *= 100
            if roe > 20:
                takeaways.append(f"🚀 Excellent ROE of {roe:.1f}% shows strong profitability")
        
        if ratios.get('growth', {}).get('Revenue_Growth', {}).get('value'):
            rev_growth = ratios['growth']['Revenue_Growth']['value']
            if isinstance(rev_growth, float) and rev_growth < 1:
                rev_growth *= 100
            if rev_growth > 10:
                takeaways.append(f"📈 Strong revenue growth of {rev_growth:.1f}%")
        
        if takeaways:
            for takeaway in takeaways:
                st.info(takeaway)
        else:
            st.info("Review the detailed ratios above for comprehensive financial analysis.")
    
    else:
        st.error(f"Could not fetch data for {symbol}. Please check the symbol and try again.")

# Educational content
with st.expander("📚 Understanding Financial Ratios"):
    st.markdown("""
    **Financial Ratios Guide:**
    
    **Valuation Ratios:**
    - **P/E Ratio**: Price divided by earnings per share. Lower values may indicate undervaluation.
    - **P/B Ratio**: Price divided by book value. Values below 1 may suggest undervaluation.
    - **P/S Ratio**: Price divided by sales. Useful for comparing companies without profits.
    
    **Profitability Ratios:**
    - **ROE**: Return on Equity measures profitability relative to shareholder equity.
    - **ROA**: Return on Assets shows how efficiently assets generate profit.
    - **Profit Margin**: Percentage of revenue that becomes profit.
    
    **Liquidity Ratios:**
    - **Current Ratio**: Current assets divided by current liabilities. Above 1.5 is generally safe.
    - **Quick Ratio**: Quick assets divided by current liabilities. More conservative than current ratio.
    
    **Leverage Ratios:**
    - **Debt-to-Equity**: Total debt divided by equity. Higher ratios indicate more financial risk.
    - **Debt Ratio**: Total debt divided by total assets.
    
    **Efficiency Ratios:**
    - **Asset Turnover**: Revenue divided by total assets. Higher values indicate better asset utilization.
    - **Inventory Turnover**: Cost of goods sold divided by inventory.
    
    **Growth Ratios:**
    - **Revenue Growth**: Year-over-year increase in revenue.
    - **Earnings Growth**: Year-over-year increase in earnings.
    """)
