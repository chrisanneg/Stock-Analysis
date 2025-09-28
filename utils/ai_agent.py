import os
import json
from google import genai
from google.genai import types
import streamlit as st
import pandas as pd

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Initialize Gemini client
def get_gemini_client():
    """Get Gemini client with proper error handling"""
    api_key = os.environ.get("GEMINI_API_KEY")
    
    if not api_key or api_key == "your-api-key-here":
        return None
    
    try:
        return genai.Client(api_key=api_key)
    except Exception as e:
        st.error(f"Failed to initialize Gemini client: {str(e)}")
        return None

client = get_gemini_client()

def get_stock_recommendation(symbol, stock_info, financial_ratios, peer_analysis, user_question=None):
    """
    Get AI-powered stock recommendation using Gemini
    
    Args:
        symbol (str): Stock ticker symbol
        stock_info (dict): Stock information
        financial_ratios (dict): Financial ratios analysis
        peer_analysis (dict): Peer comparison data
        user_question (str): Optional specific question
        
    Returns:
        str: AI recommendation
    """
    try:
        # Check if client is available
        if not client:
            return "⚠️ AI recommendations require a valid GEMINI_API_KEY environment variable. Please set your API key to enable AI-powered analysis."
        
        # Prepare context data
        context = prepare_stock_context(symbol, stock_info, financial_ratios, peer_analysis)
        
        # Create prompt based on whether user has a specific question
        if user_question:
            prompt = create_question_prompt(context, user_question)
        else:
            prompt = create_recommendation_prompt(context)
        
        # Get AI response
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        
        return response.text if response.text else "Unable to generate recommendation at this time."
        
    except Exception as e:
        return f"Error generating AI recommendation: {str(e)}\n\nNote: Make sure your GEMINI_API_KEY is properly configured."

def prepare_stock_context(symbol, stock_info, financial_ratios, peer_analysis):
    """
    Prepare comprehensive context for AI analysis
    
    Args:
        symbol (str): Stock ticker symbol
        stock_info (dict): Stock information
        financial_ratios (dict): Financial ratios
        peer_analysis (dict): Peer analysis data
        
    Returns:
        str: Formatted context
    """
    context_parts = []
    
    # Basic company information
    if stock_info and 'error' not in stock_info:
        context_parts.append(f"""
COMPANY OVERVIEW:
Company: {stock_info.get('longName', symbol)}
Symbol: {symbol}
Sector: {stock_info.get('sector', 'N/A')}
Industry: {stock_info.get('industry', 'N/A')}
Market Cap: ${stock_info.get('marketCap', 0)/1e9:.2f}B
Current Price: ${stock_info.get('currentPrice', 0):.2f}
52-Week Range: ${stock_info.get('fiftyTwoWeekLow', 0):.2f} - ${stock_info.get('fiftyTwoWeekHigh', 0):.2f}
""")
    
    # Financial metrics
    if stock_info:
        context_parts.append(f"""
KEY FINANCIAL METRICS:
P/E Ratio: {stock_info.get('trailingPE', 'N/A')}
Forward P/E: {stock_info.get('forwardPE', 'N/A')}
P/B Ratio: {stock_info.get('priceToBook', 'N/A')}
ROE: {stock_info.get('returnOnEquity', 'N/A')}
ROA: {stock_info.get('returnOnAssets', 'N/A')}
Profit Margin: {stock_info.get('profitMargins', 'N/A')}
Revenue Growth: {stock_info.get('revenueGrowth', 'N/A')}
Beta: {stock_info.get('beta', 'N/A')}
Debt/Equity: {stock_info.get('debtToEquity', 'N/A')}
""")
    
    # Financial ratios analysis
    if financial_ratios:
        context_parts.append("FINANCIAL RATIOS ANALYSIS:")
        for category, ratios in financial_ratios.items():
            if ratios:
                context_parts.append(f"\n{category.upper()}:")
                for ratio_name, ratio_data in ratios.items():
                    if ratio_data.get('value') is not None:
                        context_parts.append(f"- {ratio_name}: {ratio_data['value']:.2f}")
    
    # Peer comparison insights
    if peer_analysis and isinstance(peer_analysis, dict):
        context_parts.append(f"""
PEER COMPARISON:
- Sector: {stock_info.get('sector', 'N/A') if stock_info else 'N/A'}
- Analysis includes comparison with industry peers
""")
    
    return "\n".join(context_parts)

def create_recommendation_prompt(context):
    """
    Create prompt for general investment recommendation
    
    Args:
        context (str): Stock context data
        
    Returns:
        str: Formatted prompt
    """
    return f"""
You are an expert financial analyst providing investment advice. Based on the comprehensive stock analysis below, provide a detailed investment recommendation.

{context}

Please provide:
1. Overall Investment Recommendation (BUY/HOLD/SELL) with confidence level
2. Key Strengths (3-5 points)
3. Key Risks/Concerns (3-5 points)
4. Valuation Assessment (undervalued/fairly valued/overvalued)
5. Time Horizon Considerations (short-term vs long-term outlook)
6. Risk Level Assessment (low/medium/high risk)
7. Specific Action Items for investors

Format your response with clear headings and bullet points. Be specific and actionable in your recommendations.
"""

def create_question_prompt(context, user_question):
    """
    Create prompt for answering specific user questions
    
    Args:
        context (str): Stock context data
        user_question (str): User's specific question
        
    Returns:
        str: Formatted prompt
    """
    return f"""
You are an expert financial analyst. A user has asked a specific question about a stock. Use the comprehensive stock analysis below to provide a detailed, accurate answer.

{context}

USER QUESTION: {user_question}

Please provide a comprehensive answer that:
1. Directly addresses the user's question
2. Uses specific data from the analysis to support your answer
3. Provides relevant context and implications
4. Suggests any additional considerations
5. Is clear and easy to understand

Be specific, factual, and helpful in your response.
"""

def chat_with_ai_agent(messages, current_symbol=None, stock_data=None):
    """
    Handle conversational chat with AI agent
    
    Args:
        messages (list): List of conversation messages
        current_symbol (str): Current stock symbol being analyzed
        stock_data (dict): Current stock data for context
        
    Returns:
        str: AI response
    """
    try:
        # Check if client is available
        if not client:
            return "⚠️ AI chat requires a valid GEMINI_API_KEY environment variable. Please set your API key to enable AI-powered conversations."
        # Prepare conversation context
        conversation_prompt = "You are a helpful financial AI assistant. "
        
        if current_symbol and stock_data:
            conversation_prompt += f"""
Currently analyzing {current_symbol}. Here's the relevant data:
{prepare_stock_context(current_symbol, stock_data.get('info', {}), 
                      stock_data.get('ratios', {}), stock_data.get('peers', {}))}

"""
        
        # Add conversation history
        conversation_prompt += "Conversation history:\n"
        for msg in messages[-5:]:  # Last 5 messages for context
            role = msg.get('role', 'user')
            content = msg.get('content', '')
            conversation_prompt += f"{role.upper()}: {content}\n"
        
        conversation_prompt += "\nProvide a helpful, accurate response to the latest user message. If discussing stocks, use specific data when available."
        
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=conversation_prompt
        )
        
        return response.text if response.text else "I'm sorry, I couldn't generate a response. Please try again."
        
    except Exception as e:
        return f"Error in chat: {str(e)}"

def analyze_earnings_with_ai(symbol, earnings_data):
    """
    Analyze earnings data using AI
    
    Args:
        symbol (str): Stock symbol
        earnings_data (dict): Earnings information
        
    Returns:
        str: AI analysis of earnings
    """
    try:
        if not client:
            return "⚠️ AI earnings analysis requires a valid GEMINI_API_KEY environment variable."
            
        if not earnings_data:
            return "No earnings data available for analysis."
        
        prompt = f"""
Analyze the earnings data for {symbol} and provide insights:

EARNINGS DATA:
{format_earnings_for_ai(earnings_data)}

Please provide:
1. Earnings trend analysis (growth, consistency, seasonality)
2. Key performance indicators
3. Comparison to expectations (if available)
4. Forward-looking implications
5. Risk factors related to earnings

Be specific and focus on actionable insights for investors.
"""
        
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        
        return response.text if response.text else "Unable to analyze earnings data."
        
    except Exception as e:
        return f"Error analyzing earnings: {str(e)}"

def format_earnings_for_ai(earnings_data):
    """
    Format earnings data for AI analysis
    
    Args:
        earnings_data (dict): Raw earnings data
        
    Returns:
        str: Formatted earnings summary
    """
    formatted = []
    
    try:
        if 'earnings' in earnings_data and earnings_data['earnings'] is not None:
            earnings_df = earnings_data['earnings']
            if not earnings_df.empty:
                formatted.append("Annual Earnings:")
                for year, revenue in earnings_df['Revenue'].items():
                    earnings = earnings_df['Earnings'].get(year, 'N/A')
                    formatted.append(f"  {year}: Revenue ${revenue/1e9:.2f}B, Earnings ${earnings/1e9:.2f}B")
        
        if 'quarterly_earnings' in earnings_data and earnings_data['quarterly_earnings'] is not None:
            quarterly_df = earnings_data['quarterly_earnings']
            if not quarterly_df.empty:
                formatted.append("\nQuarterly Earnings (Recent):")
                for date, revenue in quarterly_df['Revenue'].head(4).items():
                    earnings = quarterly_df['Earnings'].get(date, 'N/A')
                    formatted.append(f"  {date}: Revenue ${revenue/1e9:.2f}B, Earnings ${earnings/1e9:.2f}B")
    
    except Exception as e:
        formatted.append(f"Error formatting earnings data: {str(e)}")
    
    return "\n".join(formatted) if formatted else "No detailed earnings data available."

def get_risk_assessment(symbol, stock_info, financial_ratios):
    """
    Get AI-powered risk assessment
    
    Args:
        symbol (str): Stock symbol
        stock_info (dict): Stock information
        financial_ratios (dict): Financial ratios
        
    Returns:
        dict: Risk assessment with score and factors
    """
    try:
        # Check if client is available
        if not client:
            return {"error": "AI risk assessment requires a valid GEMINI_API_KEY environment variable."}
        context = prepare_stock_context(symbol, stock_info, financial_ratios, {})
        
        prompt = f"""
Provide a comprehensive risk assessment for {symbol} based on the following data:

{context}

Analyze and provide:
1. Overall Risk Score (1-10, where 1 is very low risk, 10 is very high risk)
2. Top 3 Risk Factors with explanations
3. Top 3 Positive Factors (risk mitigants)
4. Industry/Sector specific risks
5. Financial health assessment
6. Volatility considerations

Format as JSON with the following structure:
{{
    "risk_score": number,
    "risk_level": "Low/Medium/High",
    "top_risks": ["risk1", "risk2", "risk3"],
    "positive_factors": ["factor1", "factor2", "factor3"],
    "sector_risks": ["risk1", "risk2"],
    "financial_health": "Strong/Moderate/Weak",
    "volatility_assessment": "description"
}}
"""
        
        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            )
        )
        
        if response.text:
            return json.loads(response.text)
        else:
            return {"error": "Unable to generate risk assessment"}
            
    except Exception as e:
        return {"error": f"Risk assessment failed: {str(e)}"}
