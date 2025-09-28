import yfinance as yf
import pandas as pd
import numpy as np
import streamlit as st
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from utils.stock_data import get_stock_info

# Industry peer mapping - major companies by sector
INDUSTRY_PEERS = {
    'Technology': ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'META', 'TSLA', 'NVDA', 'ORCL', 'CRM', 'ADBE'],
    'Financial Services': ['JPM', 'BAC', 'WFC', 'GS', 'MS', 'C', 'AXP', 'USB', 'PNC', 'COF'],
    'Healthcare': ['JNJ', 'PFE', 'UNH', 'ABBV', 'TMO', 'ABT', 'LLY', 'MDT', 'BMY', 'AMGN'],
    'Consumer Cyclical': ['AMZN', 'TSLA', 'HD', 'MCD', 'NKE', 'SBUX', 'TGT', 'LOW', 'TJX', 'F'],
    'Consumer Defensive': ['PG', 'KO', 'PEP', 'WMT', 'COST', 'CL', 'KMB', 'GIS', 'K', 'CPB'],
    'Communication Services': ['GOOGL', 'META', 'DIS', 'NFLX', 'CMCSA', 'VZ', 'T', 'CHTR', 'TMUS', 'ATVI'],
    'Energy': ['XOM', 'CVX', 'COP', 'EOG', 'SLB', 'PSX', 'VLO', 'MPC', 'KMI', 'OKE'],
    'Industrials': ['BA', 'CAT', 'GE', 'UNP', 'HON', 'UPS', 'LMT', 'RTX', 'DE', 'MMM'],
    'Real Estate': ['AMT', 'PLD', 'CCI', 'EQIX', 'SPG', 'PSA', 'O', 'WELL', 'DLR', 'AVB'],
    'Utilities': ['NEE', 'DUK', 'SO', 'D', 'AEP', 'EXC', 'XEL', 'SRE', 'PEG', 'ED'],
    'Basic Materials': ['LIN', 'APD', 'ECL', 'SHW', 'NEM', 'FCX', 'NUE', 'DOW', 'DD', 'ALB']
}

@st.cache_data(ttl=3600)
def get_industry_peers(symbol):
    """
    Get industry peers for a given stock symbol
    
    Args:
        symbol (str): Stock ticker symbol
        
    Returns:
        list: List of peer symbols
    """
    try:
        stock_info = get_stock_info(symbol)
        if not stock_info or 'error' in stock_info:
            return []
        
        sector = stock_info.get('sector', '')
        
        # Find peers in the same sector
        peers = INDUSTRY_PEERS.get(sector, [])
        
        # Remove the input symbol from peers if it exists
        if symbol in peers:
            peers.remove(symbol)
        
        return peers[:10]  # Limit to 10 peers
        
    except Exception as e:
        st.error(f"Error finding peers for {symbol}: {str(e)}")
        return []

@st.cache_data(ttl=3600)
def get_peer_comparison_data(symbol, peers):
    """
    Get comparison data for a stock and its peers
    
    Args:
        symbol (str): Main stock symbol
        peers (list): List of peer symbols
        
    Returns:
        pd.DataFrame: Comparison data
    """
    all_symbols = [symbol] + peers
    comparison_data = []
    
    for ticker in all_symbols:
        try:
            stock_info = get_stock_info(ticker)
            if stock_info and 'error' not in stock_info:
                data = {
                    'Symbol': ticker,
                    'Company': stock_info.get('longName', ticker),
                    'Market Cap': stock_info.get('marketCap', 0),
                    'P/E Ratio': stock_info.get('trailingPE'),
                    'Forward P/E': stock_info.get('forwardPE'),
                    'P/B Ratio': stock_info.get('priceToBook'),
                    'P/S Ratio': stock_info.get('priceToSalesTrailing12Months'),
                    'ROE': stock_info.get('returnOnEquity'),
                    'ROA': stock_info.get('returnOnAssets'),
                    'Profit Margin': stock_info.get('profitMargins'),
                    'Revenue Growth': stock_info.get('revenueGrowth'),
                    'Debt/Equity': stock_info.get('debtToEquity'),
                    'Current Ratio': None,  # Will calculate separately if needed
                    'Beta': stock_info.get('beta'),
                    'Price': stock_info.get('currentPrice'),
                    '52W Change %': stock_info.get('52WeekChange'),
                    'Sector': stock_info.get('sector'),
                    'Industry': stock_info.get('industry')
                }
                comparison_data.append(data)
        except Exception as e:
            continue
    
    return pd.DataFrame(comparison_data)

def calculate_peer_rankings(comparison_df, main_symbol):
    """
    Calculate rankings and percentiles for the main stock vs peers
    
    Args:
        comparison_df (pd.DataFrame): Peer comparison data
        main_symbol (str): Main stock symbol
        
    Returns:
        dict: Rankings and analysis
    """
    if comparison_df.empty:
        return {}
    
    # Metrics where higher is better
    higher_better = ['ROE', 'ROA', 'Profit Margin', 'Revenue Growth', 'Current Ratio']
    
    # Metrics where lower is better
    lower_better = ['P/E Ratio', 'Forward P/E', 'P/B Ratio', 'P/S Ratio', 'Debt/Equity', 'Beta']
    
    rankings = {}
    main_stock_row = comparison_df[comparison_df['Symbol'] == main_symbol]
    
    if main_stock_row.empty:
        return {}
    
    for metric in higher_better + lower_better:
        if metric in comparison_df.columns:
            # Remove NaN values for ranking
            valid_data = comparison_df[comparison_df[metric].notna()]
            
            if not valid_data.empty and len(valid_data) > 1:
                if metric in higher_better:
                    # Rank in descending order (higher is better)
                    valid_data = valid_data.sort_values(metric, ascending=False)
                else:
                    # Rank in ascending order (lower is better)
                    valid_data = valid_data.sort_values(metric, ascending=True)
                
                # Find the rank of the main stock
                main_rank = valid_data[valid_data['Symbol'] == main_symbol].index
                if len(main_rank) > 0:
                    rank_position = list(valid_data.index).index(main_rank[0]) + 1
                    total_companies = len(valid_data)
                    percentile = ((total_companies - rank_position) / total_companies) * 100
                    
                    rankings[metric] = {
                        'rank': rank_position,
                        'total': total_companies,
                        'percentile': percentile,
                        'value': main_stock_row[metric].iloc[0]
                    }
    
    return rankings

def perform_peer_cluster_analysis(comparison_df, main_symbol):
    """
    Perform cluster analysis to find most similar peers
    
    Args:
        comparison_df (pd.DataFrame): Peer comparison data
        main_symbol (str): Main stock symbol
        
    Returns:
        dict: Cluster analysis results
    """
    try:
        # Select numeric columns for clustering
        numeric_cols = ['Market Cap', 'P/E Ratio', 'P/B Ratio', 'ROE', 'ROA', 'Profit Margin', 'Beta']
        
        # Filter for available columns and remove NaN
        available_cols = [col for col in numeric_cols if col in comparison_df.columns]
        cluster_data = comparison_df[['Symbol'] + available_cols].dropna()
        
        if len(cluster_data) < 3:  # Need at least 3 companies for clustering
            return {'error': 'Insufficient data for cluster analysis'}
        
        # Normalize the data
        scaler = StandardScaler()
        features = cluster_data[available_cols].values
        features_scaled = scaler.fit_transform(features)
        
        # Perform K-means clustering (3 clusters)
        n_clusters = min(3, len(cluster_data))
        kmeans = KMeans(n_clusters=n_clusters, random_state=42)
        clusters = kmeans.fit_predict(features_scaled)
        
        # Add cluster labels
        cluster_data['Cluster'] = clusters
        
        # Find the cluster of the main stock
        main_cluster = cluster_data[cluster_data['Symbol'] == main_symbol]['Cluster'].iloc[0]
        similar_companies = cluster_data[cluster_data['Cluster'] == main_cluster]['Symbol'].tolist()
        
        # Remove the main stock from similar companies
        if main_symbol in similar_companies:
            similar_companies.remove(main_symbol)
        
        return {
            'cluster_data': cluster_data,
            'main_cluster': main_cluster,
            'similar_companies': similar_companies,
            'features_used': available_cols
        }
        
    except Exception as e:
        return {'error': f'Cluster analysis failed: {str(e)}'}

def calculate_valuation_metrics(comparison_df, main_symbol):
    """
    Calculate valuation analysis vs peers
    
    Args:
        comparison_df (pd.DataFrame): Peer comparison data
        main_symbol (str): Main stock symbol
        
    Returns:
        dict: Valuation analysis
    """
    valuation_metrics = ['P/E Ratio', 'Forward P/E', 'P/B Ratio', 'P/S Ratio']
    analysis = {}
    
    main_stock = comparison_df[comparison_df['Symbol'] == main_symbol]
    if main_stock.empty:
        return {}
    
    for metric in valuation_metrics:
        if metric in comparison_df.columns:
            # Calculate peer averages (excluding main stock)
            peers_data = comparison_df[comparison_df['Symbol'] != main_symbol][metric].dropna()
            
            if not peers_data.empty:
                peer_median = peers_data.median()
                peer_mean = peers_data.mean()
                main_value = main_stock[metric].iloc[0]
                
                if main_value and not pd.isna(main_value):
                    # Calculate relative valuation
                    vs_median = ((main_value - peer_median) / peer_median) * 100
                    vs_mean = ((main_value - peer_mean) / peer_mean) * 100
                    
                    analysis[metric] = {
                        'main_value': main_value,
                        'peer_median': peer_median,
                        'peer_mean': peer_mean,
                        'vs_median_pct': vs_median,
                        'vs_mean_pct': vs_mean,
                        'interpretation': get_valuation_interpretation(metric, vs_median)
                    }
    
    return analysis

def get_valuation_interpretation(metric, vs_median_pct):
    """
    Interpret valuation metrics relative to peers
    
    Args:
        metric (str): Valuation metric name
        vs_median_pct (float): Percentage difference vs peer median
        
    Returns:
        str: Interpretation
    """
    # For valuation ratios, lower is generally better (cheaper)
    if vs_median_pct < -20:
        return "Significantly undervalued vs peers"
    elif vs_median_pct < -10:
        return "Undervalued vs peers"
    elif vs_median_pct < 10:
        return "Fairly valued vs peers"
    elif vs_median_pct < 20:
        return "Overvalued vs peers"
    else:
        return "Significantly overvalued vs peers"

def get_peer_summary_insights(comparison_df, rankings, valuation_analysis, main_symbol):
    """
    Generate summary insights from peer analysis
    
    Args:
        comparison_df (pd.DataFrame): Peer comparison data
        rankings (dict): Ranking analysis
        valuation_analysis (dict): Valuation analysis
        main_symbol (str): Main stock symbol
        
    Returns:
        list: List of insights
    """
    insights = []
    
    try:
        # Market cap positioning
        if 'Market Cap' in rankings:
            rank_info = rankings['Market Cap']
            if rank_info['percentile'] > 75:
                insights.append(f"📊 {main_symbol} is among the largest companies in its peer group (top {100-rank_info['percentile']:.0f}%)")
            elif rank_info['percentile'] < 25:
                insights.append(f"📊 {main_symbol} is a smaller player in its peer group (bottom {rank_info['percentile']:.0f}%)")
        
        # Profitability insights
        profitability_metrics = ['ROE', 'ROA', 'Profit Margin']
        strong_profitability = sum(1 for metric in profitability_metrics 
                                 if metric in rankings and rankings[metric]['percentile'] > 60)
        
        if strong_profitability >= 2:
            insights.append(f"💰 {main_symbol} shows strong profitability compared to peers")
        elif strong_profitability == 0:
            insights.append(f"⚠️ {main_symbol} lags in profitability metrics compared to peers")
        
        # Valuation insights
        overvalued_count = sum(1 for metric, data in valuation_analysis.items() 
                             if data['vs_median_pct'] > 15)
        undervalued_count = sum(1 for metric, data in valuation_analysis.items() 
                              if data['vs_median_pct'] < -15)
        
        if undervalued_count > overvalued_count:
            insights.append(f"💎 {main_symbol} appears undervalued on multiple metrics vs peers")
        elif overvalued_count > undervalued_count:
            insights.append(f"⚡ {main_symbol} appears overvalued on multiple metrics vs peers")
        
        # Growth insights
        if 'Revenue Growth' in rankings:
            growth_percentile = rankings['Revenue Growth']['percentile']
            if growth_percentile > 75:
                insights.append(f"🚀 {main_symbol} is a growth leader in its peer group")
            elif growth_percentile < 25:
                insights.append(f"📉 {main_symbol} shows slower growth compared to peers")
        
        # Risk insights
        if 'Beta' in rankings:
            beta_percentile = rankings['Beta']['percentile']
            if beta_percentile > 75:
                insights.append(f"⚠️ {main_symbol} is riskier (higher beta) than most peers")
            elif beta_percentile < 25:
                insights.append(f"🛡️ {main_symbol} is less volatile (lower beta) than most peers")
        
    except Exception as e:
        insights.append("Unable to generate complete peer analysis due to data limitations")
    
    return insights
