import streamlit as st
from fetcher import fetch_and_store
from query_processor import process_query, parse_query, get_stock_data
from graph_utils import create_candlestick_chart, create_volume_chart, create_line_chart, get_price_summary
import re

st.set_page_config(
    page_title="StockInsight - AI Stock Analysis",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
    <style>
    .main {background-color: #0E1117;}
    .stTextInput > div > div > input {background-color: #262730;}
    </style>
""", unsafe_allow_html=True)

def init_session_state():
    """Initialize session state variables."""
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    if 'data_fetched' not in st.session_state:
        st.session_state.data_fetched = False

def fetch_data_on_startup(symbols):
    """Fetch stock data for given symbols."""
    with st.spinner(f"Fetching data for {', '.join(symbols)}..."):
        for symbol in symbols:
            try:
                fetch_and_store(symbol=symbol, period='1y')
            except Exception as e:
                st.error(f"Error fetching {symbol}: {str(e)}")
        st.session_state.data_fetched = True
        st.success("Data fetched successfully")

def display_charts(symbol, days_back=90):
    """Display stock charts."""
    col1, col2 = st.columns([2, 1])
    
    with col1:
        summary = get_price_summary(symbol, days_back)
        if summary:
            change_color = "green" if summary['change'] >= 0 else "red"
            st.markdown(f"""
                ### {symbol} Summary (Last {days_back} days)
                - **Current Price**: ${summary['current_price']}
                - **Change**: <span style='color:{change_color}'>${summary['change']} ({summary['change_pct']}%)</span>
                - **High**: ${summary['high']} | **Low**: ${summary['low']}
                - **Avg Volume**: {summary['avg_volume']:,}
            """, unsafe_allow_html=True)
    
    with col2:
        chart_type = st.selectbox(
            "Chart Type",
            ["Line with MA", "Candlestick", "Volume"],
            key=f"chart_type_{symbol}"
        )
    
    if chart_type == "Candlestick":
        fig = create_candlestick_chart(symbol, days_back)
    elif chart_type == "Volume":
        fig = create_volume_chart(symbol, days_back)
    else:
        fig = create_line_chart(symbol, days_back)
    
    if fig:
        st.plotly_chart(fig, use_container_width=True)
        vol_fig = create_volume_chart(symbol, days_back)
        if vol_fig and chart_type != "Volume":
            st.plotly_chart(vol_fig, use_container_width=True)
    else:
        st.warning(f"No data available for {symbol}")

def main():
    init_session_state()
    
    with st.sidebar:
        st.header("⚙️ Settings")
        
        default_symbols = st.text_input(
            "Stock Symbols (comma-separated)",
            value="AAPL,GOOGL,TSLA",
            help="Enter stock symbols to fetch data for"
        )
        
        symbols_list = [s.strip().upper() for s in default_symbols.split(',')]
        
        if not st.session_state.data_fetched:
            if st.button("🔄 Fetch Stock Data", type="primary"):
                fetch_data_on_startup(symbols_list)
        else:
            st.success("✅ Data loaded")
            if st.button("🔄 Refresh Data"):
                fetch_data_on_startup(symbols_list)
        
        st.markdown("---")
        st.markdown("### 💡 Example Queries")
        example_queries = [
            "How has AAPL performed in the last 30 days?",
            "Show TSLA performance last week",
            "GOOGL analysis last 3 months"
        ]
        
        for query in example_queries:
            if st.button(query, key=f"example_{query}"):
                st.session_state.messages.append({"role": "user", "content": query})
                st.rerun()
        
        st.markdown("---")
        st.markdown("### 📊 Quick View")
        quick_symbol = st.selectbox("Select Stock", symbols_list, key="quick_view")
        quick_days = st.slider("Days", 7, 365, 90, key="quick_days")
        
        if st.button("View Charts", type="secondary"):
            with st.expander(f"📊 {quick_symbol} Charts", expanded=True):
                display_charts(quick_symbol, quick_days)
    
    st.title("📈 StockInsight - AI-Powered Stock Analysis")
    st.markdown("*Natural language stock queries with AI-generated insights and interactive charts*")
    
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            
            if message["role"] == "assistant" and "symbol" in message:
                st.markdown("---")
                display_charts(message['symbol'], message.get('days_back', 90))
    
    if prompt := st.chat_input("Ask about stocks (e.g., 'How has AAPL performed in the last 30 days?')"):
        if not st.session_state.data_fetched:
            st.warning("⚠️ Please fetch stock data first using the sidebar button")
            return
        
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        with st.chat_message("user"):
            st.markdown(prompt)
        
        with st.chat_message("assistant"):
            with st.spinner("Analyzing..."):
                try:
                    symbol, days_back = parse_query(prompt)
                    st.info(f"🔍 Detected: **{symbol}** | Time period: **{days_back} days**")
                    
                    response = process_query(prompt)
                    
                    if "No data found" in response:
                        st.warning(response)
                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": response
                        })
                    else:
                        st.markdown(response)
                        
                        st.markdown("---")
                        display_charts(symbol, days_back)
                        
                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": response,
                            "symbol": symbol,
                            "days_back": days_back
                        })
                    
                except Exception as e:
                    error_msg = f"❌ Error: {str(e)}"
                    st.error(error_msg)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": error_msg
                    })
    
    with st.sidebar:
        st.markdown("---")
        if st.button("🗑️ Clear Chat History"):
            st.session_state.messages = []
            st.rerun()

if __name__ == "__main__":
    main()
