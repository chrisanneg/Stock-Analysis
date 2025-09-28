# SmartInvestAI Setup Instructions

## Quick Start

1. **Install Dependencies**
   ```bash
   pip install streamlit yfinance pandas plotly google-genai python-dotenv scikit-learn numpy
   ```

2. **Set up Gemini API Key (Optional but Recommended)**
   - Get a free API key from [Google AI Studio](https://makersuite.google.com/app/apikey)
   - Copy `.env.example` to `.env`
   - Add your API key to the `.env` file:
     ```
     GEMINI_API_KEY=your_actual_api_key_here
     ```

3. **Run the Application**
   ```bash
   streamlit run app.py
   ```

## Features

✅ **Working Features (No API Key Required):**
- Stock price analysis and charts
- Financial ratios calculation
- Peer comparison analysis
- Balance sheet analysis
- Market overview

⚡ **AI-Powered Features (Requires API Key):**
- AI stock recommendations
- Chat with AI agent
- Earnings analysis
- Risk assessment

## Troubleshooting

### Common Issues:

1. **"File does not exist" Error**
   - Make sure you're in the correct directory containing `app.py`
   - Use: `streamlit run "full/path/to/app.py"`

2. **Import Errors**
   - Install missing packages: `pip install package_name`
   - Check Python version compatibility (3.8+ recommended)

3. **AI Features Not Working**
   - Verify your GEMINI_API_KEY is set correctly
   - Check API key permissions and quotas

4. **Data Loading Issues**
   - Check internet connection
   - Some stock symbols may not be available via yfinance
   - Try popular symbols like AAPL, GOOGL, MSFT

## Project Structure

```
SmartInvestAI/
├── app.py                 # Main Streamlit application
├── pages/                 # Multi-page application pages
│   ├── 1_Stock_Analysis.py
│   ├── 2_AI_Chat_Agent.py
│   ├── 3_Peer_Comparison.py
│   ├── 4_Financial_Ratios.py
│   └── 5_Balance_Sheet.py
├── utils/                 # Utility modules
│   ├── stock_data.py      # Stock data fetching
│   ├── financial_ratios.py # Financial calculations
│   ├── peer_analysis.py   # Peer comparison logic
│   └── ai_agent.py        # AI integration
├── .env.example           # Environment variables template
└── README.md             # This file
```

## Usage Tips

1. **Start with Popular Stocks**: Try AAPL, GOOGL, MSFT, TSLA for reliable data
2. **Use the Sidebar**: Navigate between different analysis tools
3. **Enable AI Features**: Set up the API key for enhanced analysis
4. **Compare Multiple Stocks**: Use the peer comparison feature
5. **Check Financial Health**: Review ratios and balance sheet data

## Support

If you encounter issues:
1. Check the troubleshooting section above
2. Verify all dependencies are installed
3. Ensure you're using a supported Python version (3.8+)
4. Check that stock symbols are valid and traded