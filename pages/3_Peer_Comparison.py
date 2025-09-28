import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from utils.peer_analysis import (
    get_industry_peers, get_peer_comparison_data, calculate_peer_rankings,
    perform_peer_cluster_analysis, calculate_valuation_metrics, get_peer_summary_insights
)
from utils.stock_data import get_stock_info

st.set_page_config(page_title="Peer Comparison", page_icon="⚖️", layout="wide")

st.title("⚖️ Peer Comparison Analysis")
st.markdown("Compare stocks with industry peers to identify relative strengths, weaknesses, and valuation opportunities.")

# Stock input
col1, col2 = st.columns([2, 1])
with col1:
    symbol = st.text_input("Enter Stock Symbol", value=st.session_state.get('current_symbol', 'AAPL'))
with col2:
    if st.button("Analyze Peers", type="primary"):
        st.session_state.current_symbol = symbol.upper()
        st.rerun()

if symbol:
    symbol = symbol.upper()
    
    # Get stock info and peers
    with st.spinner("Finding industry peers..."):
        stock_info = get_stock_info(symbol)
        
        if stock_info and 'error' not in stock_info:
            peers = get_industry_peers(symbol)
            
            if peers:
                st.success(f"Found {len(peers)} peers in {stock_info.get('sector', 'the same sector')}")
                
                # Get comparison data
                with st.spinner("Fetching peer comparison data..."):
                    comparison_data = get_peer_comparison_data(symbol, peers)
                
                if not comparison_data.empty:
                    # Company overview
                    st.subheader(f"{stock_info.get('longName', symbol)} Overview")
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.metric("Sector", stock_info.get('sector', 'N/A'))
                    with col2:
                        st.metric("Industry", stock_info.get('industry', 'N/A'))
                    with col3:
                        st.metric("Market Cap", f"${stock_info.get('marketCap', 0)/1e9:.2f}B" if stock_info.get('marketCap') else "N/A")
                    
                    # Peer comparison table
                    st.subheader("📊 Peer Comparison Table")
                    
                    # Format the data for display
                    display_data = comparison_data.copy()
                    main_stock_row = display_data[display_data['Symbol'] == symbol]
                    other_stocks = display_data[display_data['Symbol'] != symbol]
                    
                    # Reorder to show main stock first
                    display_data = pd.concat([main_stock_row, other_stocks])
                    
                    # Format numerical columns
                    numeric_columns = ['Market Cap', 'P/E Ratio', 'Forward P/E', 'P/B Ratio', 'P/S Ratio', 
                                     'ROE', 'ROA', 'Profit Margin', 'Revenue Growth', 'Beta', 'Price']
                    
                    for col in numeric_columns:
                        if col in display_data.columns:
                            if col == 'Market Cap':
                                display_data[col] = display_data[col].apply(lambda x: f"${x/1e9:.2f}B" if pd.notna(x) and x > 0 else "N/A")
                            elif col == 'Price':
                                display_data[col] = display_data[col].apply(lambda x: f"${x:.2f}" if pd.notna(x) else "N/A")
                            elif col in ['ROE', 'ROA', 'Profit Margin', 'Revenue Growth', '52W Change %']:
                                display_data[col] = display_data[col].apply(lambda x: f"{x*100:.1f}%" if pd.notna(x) else "N/A")
                            else:
                                display_data[col] = display_data[col].apply(lambda x: f"{x:.2f}" if pd.notna(x) else "N/A")
                    
                    # Highlight main stock
                    def highlight_main_stock(row):
                        if row['Symbol'] == symbol:
                            return ['background-color: #e6f3ff'] * len(row)
                        return [''] * len(row)
                    
                    st.dataframe(
                        display_data[['Symbol', 'Company', 'Market Cap', 'P/E Ratio', 'P/B Ratio', 
                                    'ROE', 'ROA', 'Profit Margin', 'Revenue Growth', 'Beta']].style.apply(highlight_main_stock, axis=1),
                        use_container_width=True,
                        height=400
                    )
                    
                    # Rankings and percentiles
                    rankings = calculate_peer_rankings(comparison_data, symbol)
                    
                    if rankings:
                        st.subheader("📈 Performance Rankings")
                        
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.write("**Relative Performance vs Peers:**")
                            for metric, data in rankings.items():
                                if data['percentile'] >= 75:
                                    emoji = "🟢"
                                elif data['percentile'] >= 50:
                                    emoji = "🟡"
                                else:
                                    emoji = "🔴"
                                
                                st.write(f"{emoji} **{metric}:** Rank {data['rank']}/{data['total']} ({data['percentile']:.0f}th percentile)")
                        
                        with col2:
                            # Create percentile chart
                            metrics = list(rankings.keys())[:6]  # Top 6 metrics
                            percentiles = [rankings[m]['percentile'] for m in metrics]
                            
                            fig = go.Figure(go.Bar(
                                x=percentiles,
                                y=metrics,
                                orientation='h',
                                marker=dict(
                                    color=percentiles,
                                    colorscale='RdYlGn',
                                    cmin=0,
                                    cmax=100
                                )
                            ))
                            
                            fig.update_layout(
                                title=f"{symbol} Percentile Rankings vs Peers",
                                xaxis_title="Percentile",
                                height=300,
                                xaxis=dict(range=[0, 100])
                            )
                            
                            st.plotly_chart(fig, use_container_width=True)
                    
                    # Valuation analysis
                    valuation_analysis = calculate_valuation_metrics(comparison_data, symbol)
                    
                    if valuation_analysis:
                        st.subheader("💰 Valuation Analysis")
                        
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.write("**Valuation vs Peer Median:**")
                            for metric, data in valuation_analysis.items():
                                vs_median = data['vs_median_pct']
                                if vs_median < -15:
                                    emoji = "💎"  # Undervalued
                                    color = "green"
                                elif vs_median > 15:
                                    emoji = "⚠️"  # Overvalued
                                    color = "red"
                                else:
                                    emoji = "⚖️"  # Fairly valued
                                    color = "blue"
                                
                                st.markdown(f"{emoji} **{metric}:** {data['main_value']:.2f} vs {data['peer_median']:.2f} median ({vs_median:+.1f}%)")
                                st.caption(data['interpretation'])
                        
                        with col2:
                            # Valuation comparison chart
                            metrics = list(valuation_analysis.keys())[:4]
                            main_values = [valuation_analysis[m]['main_value'] for m in metrics]
                            peer_medians = [valuation_analysis[m]['peer_median'] for m in metrics]
                            
                            fig = go.Figure()
                            fig.add_trace(go.Bar(name=symbol, x=metrics, y=main_values, marker_color='blue'))
                            fig.add_trace(go.Bar(name='Peer Median', x=metrics, y=peer_medians, marker_color='lightgray'))
                            
                            fig.update_layout(
                                title="Valuation Metrics Comparison",
                                barmode='group',
                                height=300
                            )
                            
                            st.plotly_chart(fig, use_container_width=True)
                    
                    # Cluster analysis
                    st.subheader("🎯 Similar Companies Analysis")
                    cluster_results = perform_peer_cluster_analysis(comparison_data, symbol)
                    
                    if 'error' not in cluster_results:
                        similar_companies = cluster_results.get('similar_companies', [])
                        
                        if similar_companies:
                            st.write(f"**Most Similar Companies to {symbol}:**")
                            similar_data = comparison_data[comparison_data['Symbol'].isin(similar_companies)]
                            
                            col1, col2 = st.columns([1, 1])
                            
                            with col1:
                                for idx, row in similar_data.iterrows():
                                    st.write(f"• **{row['Symbol']}** - {row['Company']}")
                            
                            with col2:
                                # Similarity scatter plot
                                if len(cluster_results.get('features_used', [])) >= 2:
                                    fig = px.scatter(
                                        cluster_results['cluster_data'],
                                        x=cluster_results['features_used'][0],
                                        y=cluster_results['features_used'][1],
                                        color='Cluster',
                                        text='Symbol',
                                        title="Company Clustering"
                                    )
                                    fig.update_traces(textposition="top center")
                                    fig.update_layout(height=300)
                                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Sector comparison charts
                    st.subheader("📈 Visual Comparisons")
                    
                    tab1, tab2, tab3 = st.tabs(["Profitability", "Valuation", "Growth"])
                    
                    with tab1:
                        # Profitability scatter plot
                        fig = px.scatter(
                            comparison_data,
                            x='ROE',
                            y='Profit Margin',
                            size='Market Cap',
                            hover_name='Symbol',
                            title="Profitability: ROE vs Profit Margin",
                            labels={'ROE': 'Return on Equity', 'Profit Margin': 'Profit Margin'}
                        )
                        
                        # Highlight main stock
                        main_point = comparison_data[comparison_data['Symbol'] == symbol]
                        if not main_point.empty:
                            fig.add_trace(go.Scatter(
                                x=main_point['ROE'],
                                y=main_point['Profit Margin'],
                                mode='markers',
                                marker=dict(color='red', size=15, symbol='star'),
                                name=f'{symbol} (You)',
                                showlegend=True
                            ))
                        
                        st.plotly_chart(fig, use_container_width=True)
                    
                    with tab2:
                        # Valuation scatter plot
                        fig = px.scatter(
                            comparison_data,
                            x='P/E Ratio',
                            y='P/B Ratio',
                            size='Market Cap',
                            hover_name='Symbol',
                            title="Valuation: P/E vs P/B Ratio"
                        )
                        
                        # Highlight main stock
                        main_point = comparison_data[comparison_data['Symbol'] == symbol]
                        if not main_point.empty:
                            fig.add_trace(go.Scatter(
                                x=main_point['P/E Ratio'],
                                y=main_point['P/B Ratio'],
                                mode='markers',
                                marker=dict(color='red', size=15, symbol='star'),
                                name=f'{symbol} (You)',
                                showlegend=True
                            ))
                        
                        st.plotly_chart(fig, use_container_width=True)
                    
                    with tab3:
                        # Growth vs Risk
                        fig = px.scatter(
                            comparison_data,
                            x='Beta',
                            y='Revenue Growth',
                            size='Market Cap',
                            hover_name='Symbol',
                            title="Growth vs Risk: Revenue Growth vs Beta",
                            labels={'Beta': 'Beta (Risk)', 'Revenue Growth': 'Revenue Growth'}
                        )
                        
                        # Highlight main stock
                        main_point = comparison_data[comparison_data['Symbol'] == symbol]
                        if not main_point.empty:
                            fig.add_trace(go.Scatter(
                                x=main_point['Beta'],
                                y=main_point['Revenue Growth'],
                                mode='markers',
                                marker=dict(color='red', size=15, symbol='star'),
                                name=f'{symbol} (You)',
                                showlegend=True
                            ))
                        
                        st.plotly_chart(fig, use_container_width=True)
                    
                    # Summary insights
                    st.subheader("🔍 Key Insights")
                    insights = get_peer_summary_insights(comparison_data, rankings, valuation_analysis, symbol)
                    
                    if insights:
                        for insight in insights:
                            st.info(insight)
                    else:
                        st.info("Analysis complete. Review the charts and tables above for detailed peer comparison.")
                
                else:
                    st.error("Could not fetch sufficient peer data for comparison.")
            else:
                st.warning(f"No peers found for {symbol} in sector: {stock_info.get('sector', 'Unknown')}")
        else:
            st.error(f"Could not fetch data for {symbol}. Please check the symbol and try again.")

# Instructions
with st.expander("📖 How to Use Peer Comparison"):
    st.markdown("""
    **Peer Comparison Analysis helps you:**
    
    1. **Identify Relative Performance**: See how your stock ranks against industry peers
    2. **Find Valuation Opportunities**: Discover if a stock is under/overvalued vs peers
    3. **Understand Competitive Position**: Analyze market share and financial strength
    4. **Risk Assessment**: Compare risk metrics and volatility
    
    **Key Metrics Explained:**
    - **Percentile Rankings**: Higher percentiles mean better performance vs peers
    - **Valuation vs Median**: Negative % = undervalued, Positive % = overvalued
    - **Cluster Analysis**: Finds companies with similar financial characteristics
    
    **Investment Insights:**
    - Look for stocks with strong fundamentals (high ROE, profit margins) but reasonable valuations
    - Consider similar companies for diversification or alternatives
    - Pay attention to sector-wide trends and outliers
    """)
