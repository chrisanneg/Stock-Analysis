import streamlit as st
from utils.ai_agent import chat_with_ai_agent, get_stock_recommendation
from utils.stock_data import get_stock_info, get_financial_statements
from utils.financial_ratios import calculate_all_ratios

st.set_page_config(page_title="AI Chat Agent", page_icon="🤖", layout="wide")

st.title("🤖 AI Financial Chat Agent")
st.markdown("Ask questions about stocks, get investment insights, and discuss financial strategies with our AI-powered agent.")

# API Key Status Check
import os
from utils.ai_agent import client
api_key_status = bool(os.environ.get("GEMINI_API_KEY"))
client_status = client is not None

col1, col2 = st.columns(2)
with col1:
    if api_key_status:
        st.success("✅ API Key: Loaded")
    else:
        st.error("❌ API Key: Not Found")
        
with col2:
    if client_status:
        st.success("✅ AI Client: Connected")
    else:
        st.error("❌ AI Client: Not Connected")

if not client_status:
    st.warning("🔧 AI features are disabled. Please check your GEMINI_API_KEY environment variable.")

# Initialize chat history
if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = [
        {"role": "assistant", "content": "Hello! I'm your AI financial advisor. I can help you analyze stocks, discuss investment strategies, and answer questions about financial markets. What would you like to know?"}
    ]

# Sidebar for current stock context
st.sidebar.title("📊 Current Stock Context")
current_symbol = st.sidebar.text_input("Stock Symbol for Context", value=st.session_state.get('current_symbol', ''))

if current_symbol:
    current_symbol = current_symbol.upper()
    st.session_state.current_symbol = current_symbol
    
    # Load stock data for context
    if f"stock_data_{current_symbol}" not in st.session_state:
        with st.spinner(f"Loading {current_symbol} data for context..."):
            stock_info = get_stock_info(current_symbol)
            financial_statements = get_financial_statements(current_symbol)
            ratios = calculate_all_ratios(stock_info, financial_statements) if stock_info and 'error' not in stock_info else {}
            
            st.session_state[f"stock_data_{current_symbol}"] = {
                'info': stock_info,
                'statements': financial_statements,
                'ratios': ratios
            }
    
    stock_data = st.session_state[f"stock_data_{current_symbol}"]
    
    if stock_data['info'] and 'error' not in stock_data['info']:
        st.sidebar.success(f"Context: {stock_data['info'].get('longName', current_symbol)}")
        st.sidebar.write(f"**Price:** ${stock_data['info'].get('currentPrice', 0):.2f}")
        st.sidebar.write(f"**Sector:** {stock_data['info'].get('sector', 'N/A')}")
        st.sidebar.write(f"**P/E:** {stock_data['info'].get('trailingPE', 'N/A')}")
    else:
        st.sidebar.error(f"Could not load data for {current_symbol}")

# Quick action buttons
st.subheader("🚀 Quick Actions")
col1, col2, col3, col4 = st.columns(4)

with col1:
    if st.button("📈 Stock Analysis", help="Get analysis of current stock"):
        if current_symbol and f"stock_data_{current_symbol}" in st.session_state:
            stock_data = st.session_state[f"stock_data_{current_symbol}"]
            prompt = f"Please provide a comprehensive analysis of {current_symbol} including valuation, strengths, risks, and investment recommendation."
            st.session_state.chat_messages.append({"role": "user", "content": prompt})

with col2:
    if st.button("💰 Investment Strategy", help="Discuss investment strategies"):
        prompt = "What are some effective investment strategies for the current market conditions? Please consider different risk profiles."
        st.session_state.chat_messages.append({"role": "user", "content": prompt})

with col3:
    if st.button("⚖️ Risk Assessment", help="Analyze investment risks"):
        if current_symbol:
            prompt = f"What are the main risk factors I should consider when investing in {current_symbol}? How can I manage these risks?"
            st.session_state.chat_messages.append({"role": "user", "content": prompt})
        else:
            prompt = "What are general risk factors to consider in stock investing and how can I manage portfolio risk?"
            st.session_state.chat_messages.append({"role": "user", "content": prompt})

with col4:
    if st.button("📊 Market Outlook", help="Get market insights"):
        prompt = "What's your outlook on the current stock market? What sectors or trends should investors watch?"
        st.session_state.chat_messages.append({"role": "user", "content": prompt})

# Chat interface
st.subheader("💬 Chat Interface")

# Display chat messages
chat_container = st.container()
with chat_container:
    for message in st.session_state.chat_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("Ask me anything about stocks and investing..."):
    # Add user message to chat history
    st.session_state.chat_messages.append({"role": "user", "content": prompt})
    
    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Generate AI response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            # Prepare context for AI
            context_data = None
            if current_symbol and f"stock_data_{current_symbol}" in st.session_state:
                context_data = st.session_state[f"stock_data_{current_symbol}"]
            
            # Get AI response
            response = chat_with_ai_agent(
                st.session_state.chat_messages,
                current_symbol,
                context_data
            )
            
            st.markdown(response)
            
            # Add assistant response to chat history
            st.session_state.chat_messages.append({"role": "assistant", "content": response})

# Chat management
st.sidebar.markdown("---")
st.sidebar.subheader("Chat Management")

if st.sidebar.button("🗑️ Clear Chat History"):
    st.session_state.chat_messages = [
        {"role": "assistant", "content": "Hello! I'm your AI financial advisor. I can help you analyze stocks, discuss investment strategies, and answer questions about financial markets. What would you like to know?"}
    ]
    st.rerun()

if st.sidebar.button("💾 Export Chat"):
    chat_text = ""
    for msg in st.session_state.chat_messages:
        role = msg["role"].upper()
        content = msg["content"]
        chat_text += f"{role}: {content}\n\n"
    
    st.sidebar.download_button(
        label="Download Chat History",
        data=chat_text,
        file_name=f"ai_chat_history_{current_symbol if current_symbol else 'general'}.txt",
        mime="text/plain"
    )

# Suggested questions
st.sidebar.markdown("---")
st.sidebar.subheader("💡 Suggested Questions")

suggested_questions = [
    "What makes a good investment?",
    "How do I evaluate a stock's valuation?",
    "What's the difference between growth and value investing?",
    "How much should I diversify my portfolio?",
    "When should I sell a stock?",
    "What are key financial ratios to watch?",
    "How do interest rates affect stock prices?",
    "What's a good P/E ratio?",
    "Should I invest in dividends or growth stocks?",
    "How do I research a company before investing?"
]

for question in suggested_questions:
    if st.sidebar.button(question, key=f"suggest_{hash(question)}"):
        st.session_state.chat_messages.append({"role": "user", "content": question})
        st.rerun()

# Tips section
st.sidebar.markdown("---")
st.sidebar.subheader("💡 Tips")
st.sidebar.markdown("""
**How to get better responses:**
- Be specific about your investment goals
- Mention your risk tolerance
- Ask about specific stocks by setting context
- Include timeframe for investments
- Ask follow-up questions for clarification

**Example questions:**
- "Should I buy AAPL for long-term growth?"
- "Compare MSFT vs GOOGL for my tech allocation"
- "What's a safe allocation for retirement?"
""")
