import pandas as pd
import numpy as np
import streamlit as st

def calculate_all_ratios(stock_info, financial_statements):
    """
    Calculate comprehensive financial ratios
    
    Args:
        stock_info (dict): Stock information from yfinance
        financial_statements (dict): Financial statements data
        
    Returns:
        dict: Calculated ratios with categories
    """
    ratios = {
        'valuation': {},
        'profitability': {},
        'liquidity': {},
        'leverage': {},
        'efficiency': {},
        'growth': {}
    }
    
    try:
        # Valuation Ratios
        ratios['valuation'] = calculate_valuation_ratios(stock_info)
        
        # Profitability Ratios
        ratios['profitability'] = calculate_profitability_ratios(stock_info, financial_statements)
        
        # Liquidity Ratios
        ratios['liquidity'] = calculate_liquidity_ratios(financial_statements)
        
        # Leverage Ratios
        ratios['leverage'] = calculate_leverage_ratios(financial_statements)
        
        # Efficiency Ratios
        ratios['efficiency'] = calculate_efficiency_ratios(stock_info, financial_statements)
        
        # Growth Ratios
        ratios['growth'] = calculate_growth_ratios(stock_info, financial_statements)
        
    except Exception as e:
        st.error(f"Error calculating ratios: {str(e)}")
    
    return ratios

def calculate_valuation_ratios(stock_info):
    """Calculate valuation ratios"""
    ratios = {}
    
    try:
        # P/E Ratio
        ratios['PE_Ratio'] = {
            'value': stock_info.get('trailingPE'),
            'description': 'Price-to-Earnings ratio measures how much investors pay per dollar of earnings',
            'benchmark': 'Industry average varies; lower may indicate undervaluation'
        }
        
        # Forward P/E
        ratios['Forward_PE'] = {
            'value': stock_info.get('forwardPE'),
            'description': 'Forward P/E uses expected earnings for the next 12 months',
            'benchmark': 'Compare with trailing P/E and industry averages'
        }
        
        # P/B Ratio
        ratios['PB_Ratio'] = {
            'value': stock_info.get('priceToBook'),
            'description': 'Price-to-Book ratio compares market value to book value',
            'benchmark': 'Below 1.0 may indicate undervaluation, but consider industry'
        }
        
        # P/S Ratio
        ratios['PS_Ratio'] = {
            'value': stock_info.get('priceToSalesTrailing12Months'),
            'description': 'Price-to-Sales ratio useful for companies with no profits',
            'benchmark': 'Varies significantly by industry and growth stage'
        }
        
        # EV/EBITDA
        enterprise_value = stock_info.get('enterpriseValue')
        ebitda = stock_info.get('ebitda')
        if enterprise_value and ebitda and ebitda > 0:
            ratios['EV_EBITDA'] = {
                'value': enterprise_value / ebitda,
                'description': 'Enterprise Value to EBITDA ratio',
                'benchmark': 'Generally, 10-15 is reasonable for mature companies'
            }
        
    except Exception as e:
        pass
    
    return ratios

def calculate_profitability_ratios(stock_info, financial_statements):
    """Calculate profitability ratios"""
    ratios = {}
    
    try:
        # ROE (Return on Equity)
        ratios['ROE'] = {
            'value': stock_info.get('returnOnEquity'),
            'description': 'Return on Equity measures profitability relative to shareholder equity',
            'benchmark': 'Above 15% is generally considered good'
        }
        
        # ROA (Return on Assets)
        ratios['ROA'] = {
            'value': stock_info.get('returnOnAssets'),
            'description': 'Return on Assets measures how efficiently assets generate profit',
            'benchmark': 'Above 5% is generally considered good'
        }
        
        # Profit Margin
        ratios['Profit_Margin'] = {
            'value': stock_info.get('profitMargins'),
            'description': 'Net profit margin shows percentage of revenue that becomes profit',
            'benchmark': 'Varies by industry; higher is generally better'
        }
        
        # Operating Margin
        ratios['Operating_Margin'] = {
            'value': stock_info.get('operatingMargins'),
            'description': 'Operating margin shows profitability from core operations',
            'benchmark': 'Above 15% is generally strong'
        }
        
        # Gross Margin
        ratios['Gross_Margin'] = {
            'value': stock_info.get('grossMargins'),
            'description': 'Gross margin shows profitability after cost of goods sold',
            'benchmark': 'Varies significantly by industry'
        }
        
    except Exception as e:
        pass
    
    return ratios

def calculate_liquidity_ratios(financial_statements):
    """Calculate liquidity ratios"""
    ratios = {}
    
    try:
        if financial_statements and 'balance_sheet' in financial_statements:
            balance_sheet = financial_statements['balance_sheet']
            
            if not balance_sheet.empty:
                latest_data = balance_sheet.iloc[:, 0]  # Most recent quarter
                
                # Current Ratio
                current_assets = latest_data.get('Current Assets')
                current_liabilities = latest_data.get('Current Liabilities')
                
                if current_assets and current_liabilities and current_liabilities != 0:
                    ratios['Current_Ratio'] = {
                        'value': current_assets / current_liabilities,
                        'description': 'Current ratio measures ability to pay short-term obligations',
                        'benchmark': 'Above 1.0 is good; 1.5-3.0 is typically healthy'
                    }
                
                # Quick Ratio (Acid Test)
                cash = latest_data.get('Cash And Cash Equivalents', 0)
                short_term_investments = latest_data.get('Other Short Term Investments', 0)
                receivables = latest_data.get('Accounts Receivable', 0)
                
                if current_liabilities and current_liabilities != 0:
                    quick_assets = cash + short_term_investments + receivables
                    ratios['Quick_Ratio'] = {
                        'value': quick_assets / current_liabilities,
                        'description': 'Quick ratio measures immediate liquidity without inventory',
                        'benchmark': 'Above 1.0 indicates good short-term liquidity'
                    }
                
                # Cash Ratio
                if current_liabilities and current_liabilities != 0:
                    ratios['Cash_Ratio'] = {
                        'value': (cash + short_term_investments) / current_liabilities,
                        'description': 'Cash ratio measures ability to pay debts with cash only',
                        'benchmark': 'Above 0.2 is generally considered adequate'
                    }
                
    except Exception as e:
        pass
    
    return ratios

def calculate_leverage_ratios(financial_statements):
    """Calculate leverage/debt ratios"""
    ratios = {}
    
    try:
        if financial_statements and 'balance_sheet' in financial_statements:
            balance_sheet = financial_statements['balance_sheet']
            
            if not balance_sheet.empty:
                latest_data = balance_sheet.iloc[:, 0]
                
                # Debt-to-Equity Ratio
                total_debt = latest_data.get('Total Debt', 0)
                total_equity = latest_data.get('Total Equity Gross Minority Interest', 0)
                
                if total_equity and total_equity != 0:
                    ratios['Debt_to_Equity'] = {
                        'value': total_debt / total_equity,
                        'description': 'Debt-to-Equity ratio measures financial leverage',
                        'benchmark': 'Below 0.5 is conservative; above 1.0 may indicate high risk'
                    }
                
                # Debt Ratio
                total_assets = latest_data.get('Total Assets', 0)
                if total_assets and total_assets != 0:
                    ratios['Debt_Ratio'] = {
                        'value': total_debt / total_assets,
                        'description': 'Debt ratio shows proportion of assets financed by debt',
                        'benchmark': 'Below 0.4 is generally considered low risk'
                    }
                
                # Equity Ratio
                if total_assets and total_assets != 0:
                    ratios['Equity_Ratio'] = {
                        'value': total_equity / total_assets,
                        'description': 'Equity ratio shows proportion of assets financed by equity',
                        'benchmark': 'Higher ratios indicate lower financial risk'
                    }
                
    except Exception as e:
        pass
    
    return ratios

def calculate_efficiency_ratios(stock_info, financial_statements):
    """Calculate efficiency ratios"""
    ratios = {}
    
    try:
        # Asset Turnover
        revenue = stock_info.get('totalRevenue')
        total_assets = None
        
        if financial_statements and 'balance_sheet' in financial_statements:
            balance_sheet = financial_statements['balance_sheet']
            if not balance_sheet.empty:
                total_assets = balance_sheet.iloc[:, 0].get('Total Assets')
        
        if revenue and total_assets and total_assets != 0:
            ratios['Asset_Turnover'] = {
                'value': revenue / total_assets,
                'description': 'Asset turnover measures how efficiently assets generate revenue',
                'benchmark': 'Higher values indicate more efficient asset utilization'
            }
        
        # Inventory Turnover
        cost_of_revenue = stock_info.get('costOfRevenue')
        if financial_statements and 'balance_sheet' in financial_statements:
            balance_sheet = financial_statements['balance_sheet']
            if not balance_sheet.empty:
                inventory = balance_sheet.iloc[:, 0].get('Inventory')
                if cost_of_revenue and inventory and inventory != 0:
                    ratios['Inventory_Turnover'] = {
                        'value': cost_of_revenue / inventory,
                        'description': 'Inventory turnover measures how quickly inventory is sold',
                        'benchmark': 'Higher values generally indicate efficient inventory management'
                    }
        
    except Exception as e:
        pass
    
    return ratios

def calculate_growth_ratios(stock_info, financial_statements):
    """Calculate growth ratios"""
    ratios = {}
    
    try:
        # Revenue Growth
        ratios['Revenue_Growth'] = {
            'value': stock_info.get('revenueGrowth'),
            'description': 'Revenue growth rate (year-over-year)',
            'benchmark': 'Positive growth is generally favorable; compare with industry'
        }
        
        # Earnings Growth
        ratios['Earnings_Growth'] = {
            'value': stock_info.get('earningsGrowth'),
            'description': 'Earnings growth rate (year-over-year)',
            'benchmark': 'Consistent positive growth is favorable'
        }
        
        # EPS Growth (calculated from quarterly data if available)
        if financial_statements and 'quarterly_income' in financial_statements:
            quarterly_income = financial_statements['quarterly_income']
            if not quarterly_income.empty and len(quarterly_income.columns) >= 2:
                try:
                    latest_eps = quarterly_income.loc['Diluted EPS'].iloc[0]
                    prev_eps = quarterly_income.loc['Diluted EPS'].iloc[1]
                    if latest_eps and prev_eps and prev_eps != 0:
                        eps_growth = ((latest_eps - prev_eps) / prev_eps) * 100
                        ratios['EPS_Growth'] = {
                            'value': eps_growth,
                            'description': 'Quarterly EPS growth rate',
                            'benchmark': 'Positive growth indicates improving profitability'
                        }
                except:
                    pass
        
    except Exception as e:
        pass
    
    return ratios

def get_ratio_interpretation(ratio_name, value):
    """
    Get interpretation of ratio values
    
    Args:
        ratio_name (str): Name of the ratio
        value (float): Ratio value
        
    Returns:
        dict: Interpretation with color and status
    """
    interpretations = {
        'PE_Ratio': {
            'excellent': (0, 15, 'green'),
            'good': (15, 25, 'yellow'),
            'poor': (25, float('inf'), 'red')
        },
        'Current_Ratio': {
            'excellent': (1.5, 3.0, 'green'),
            'good': (1.0, 1.5, 'yellow'),
            'poor': (0, 1.0, 'red')
        },
        'Debt_to_Equity': {
            'excellent': (0, 0.3, 'green'),
            'good': (0.3, 0.7, 'yellow'),
            'poor': (0.7, float('inf'), 'red')
        },
        'ROE': {
            'excellent': (0.15, float('inf'), 'green'),
            'good': (0.10, 0.15, 'yellow'),
            'poor': (0, 0.10, 'red')
        }
    }
    
    if ratio_name not in interpretations or value is None:
        return {'status': 'neutral', 'color': 'gray'}
    
    ranges = interpretations[ratio_name]
    for status, (min_val, max_val, color) in ranges.items():
        if min_val <= value < max_val:
            return {'status': status, 'color': color}
    
    return {'status': 'neutral', 'color': 'gray'}

def format_ratio_value(value):
    """Format ratio value for display"""
    if value is None:
        return "N/A"
    
    try:
        if isinstance(value, (int, float)):
            if abs(value) < 0.01:
                return f"{value:.4f}"
            elif abs(value) < 1:
                return f"{value:.3f}"
            elif abs(value) < 100:
                return f"{value:.2f}"
            else:
                return f"{value:,.0f}"
        else:
            return str(value)
    except:
        return "N/A"
