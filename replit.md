# AI-Powered Stock Analysis Platform

## Overview

This is a comprehensive stock analysis platform built with Streamlit that provides AI-powered financial insights using Google's Gemini API. The application offers multiple analysis modules including stock overview, AI chat agent, peer comparison, financial ratios, and balance sheet analysis.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit web application framework
- **Layout**: Multi-page application with sidebar navigation
- **Visualization**: Plotly for interactive charts and graphs
- **UI Components**: Streamlit's built-in components (metrics, columns, tabs, buttons)

### Backend Architecture
- **Data Source**: Yahoo Finance API via yfinance library
- **AI Integration**: Google Gemini API for natural language processing and recommendations
- **Data Processing**: Pandas for data manipulation and analysis
- **Caching**: Streamlit's built-in caching system for performance optimization

### Application Structure
```
├── app.py (Main entry point)
├── pages/
│   ├── 1_Stock_Analysis.py
│   ├── 2_AI_Chat_Agent.py
│   ├── 3_Peer_Comparison.py
│   ├── 4_Financial_Ratios.py
│   └── 5_Balance_Sheet.py
└── utils/
    ├── stock_data.py
    ├── financial_ratios.py
    ├── ai_agent.py
    └── peer_analysis.py
```

## Key Components

### 1. Stock Data Module (`utils/stock_data.py`)
- Fetches real-time stock information from Yahoo Finance
- Retrieves historical price data with configurable time periods
- Implements caching to optimize API calls and improve performance
- Handles error cases and validates data integrity

### 2. AI Agent Module (`utils/ai_agent.py`)
- Integrates with Google Gemini API for natural language processing
- Provides stock recommendations based on comprehensive analysis
- Supports conversational chat interface for user queries
- Analyzes earnings and financial data with AI insights

### 3. Financial Ratios Module (`utils/financial_ratios.py`)
- Calculates comprehensive financial ratios across six categories:
  - Valuation ratios (P/E, P/B, P/S, etc.)
  - Profitability ratios (ROE, ROA, profit margins)
  - Liquidity ratios (current ratio, quick ratio)
  - Leverage ratios (debt-to-equity, interest coverage)
  - Efficiency ratios (asset turnover, inventory turnover)
  - Growth ratios (revenue growth, earnings growth)

### 4. Peer Analysis Module (`utils/peer_analysis.py`)
- Maintains industry peer mappings across 11 major sectors
- Performs comparative analysis against industry peers
- Implements clustering analysis using scikit-learn
- Calculates relative valuation metrics and rankings

### 5. Page Components
- **Stock Analysis**: Comprehensive stock overview with key metrics and charts
- **AI Chat Agent**: Interactive chat interface for personalized investment insights
- **Peer Comparison**: Industry peer analysis and benchmarking
- **Financial Ratios**: Detailed ratio analysis with interpretations
- **Balance Sheet**: Deep dive into financial position and statements

## Data Flow

1. **User Input**: Stock symbol entered through web interface
2. **Data Fetching**: yfinance retrieves stock data from Yahoo Finance API
3. **Data Processing**: Raw data processed through utility modules
4. **AI Analysis**: Gemini API analyzes processed data for insights
5. **Visualization**: Plotly generates interactive charts and graphs
6. **Caching**: Streamlit caches results for performance optimization
7. **User Interface**: Results displayed through Streamlit components

## External Dependencies

### APIs and Services
- **Yahoo Finance API**: Primary data source for stock information
- **Google Gemini API**: AI-powered analysis and recommendations
- **Streamlit Cloud**: Hosting and deployment platform

### Python Libraries
- **Core Framework**: streamlit
- **Data Sources**: yfinance
- **Data Processing**: pandas, numpy
- **Visualization**: plotly
- **AI Integration**: google-genai
- **Machine Learning**: scikit-learn (for clustering analysis)
- **Date/Time**: datetime

### Environment Variables
- `GEMINI_API_KEY`: Required for AI agent functionality

## Deployment Strategy

### Platform
- **Primary**: Streamlit Cloud (streamlit.io)
- **Alternative**: Can be deployed on any Python-compatible platform

### Configuration
- Multi-page Streamlit application with sidebar navigation
- Responsive layout using Streamlit's column system
- Session state management for user context persistence
- Caching strategy to minimize API calls and improve performance

### Performance Optimizations
- TTL-based caching for API calls (5 minutes for stock data, 1 hour for peer data)
- Lazy loading of financial data to reduce initial load time
- Efficient data structures using pandas DataFrames
- Minimal external API calls through intelligent caching

### Error Handling
- Comprehensive error handling for API failures
- Graceful degradation when data is unavailable
- User-friendly error messages
- Fallback mechanisms for missing data points

The architecture prioritizes user experience through a clean, intuitive interface while providing comprehensive financial analysis capabilities powered by AI. The modular design allows for easy extension and maintenance of individual components.