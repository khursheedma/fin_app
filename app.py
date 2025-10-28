# ============================================================================
# FILE 7: app.py - Streamlit Multi-Tab UI
# ============================================================================

from config import Config
from knowledge_base import FINANCIAL_KNOWLEDGE
from market_data import MarketDataProvider
from orchestraor import AgentOrchestrator
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from vector_store import VectorStoreManager
import os

class FinnieApp:
    """Main Streamlit application"""
    
    def __init__(self):
        self.config = Config()
        self.initialize_session_state()
        self.setup_components()
    
    def initialize_session_state(self):
        """Initialize session state variables"""
        if 'initialized' not in st.session_state:
            st.session_state.initialized = False
            st.session_state.messages = []
            st.session_state.portfolio = {}
            st.session_state.user_profile = {
                'risk_tolerance': 'moderate',
                'experience_level': 'beginner'
            }
    
    def setup_components(self):
        """Setup core components"""
        try:
            if not st.session_state.initialized:
                with st.spinner("Initializing Finnie..."):

                    # Check if vector store exists
                    vector_store_path = os.path.join(
                    self.config.VECTOR_STORE_PATH, 
                    "index.faiss"
                    )
                    # Initialize vector store
                    self.vector_store = VectorStoreManager(self.config)
                    # self.vector_store.build_knowledge_base(FINANCIAL_KNOWLEDGE)

                    # Load existing or build new
                    if os.path.exists(vector_store_path):
                        st.info("Loading existing vector store...")
                        loaded = self.vector_store.load()
                        if not loaded:
                            st.warning("Load failed, rebuilding...")
                            self.vector_store.build_knowledge_base(FINANCIAL_KNOWLEDGE)
                            self.vector_store.save()
                    else:
                        st.info("Building new vector store...")
                        self.vector_store.build_knowledge_base(FINANCIAL_KNOWLEDGE)
                        self.vector_store.save()
                    
                    # Initialize orchestrator
                    self.orchestrator = AgentOrchestrator(self.config, self.vector_store)
                    
                    st.session_state.initialized = True
                    st.session_state.vector_store = self.vector_store
                    st.session_state.orchestrator = self.orchestrator

                    st.success("✅ Finnie initialized with RAG!")
            else:
                self.vector_store = st.session_state.vector_store
                self.orchestrator = st.session_state.orchestrator
                
        except Exception as e:
            st.error(f"Initialization error: {e}")
            st.stop()
    
    def render_chat_tab(self):
        """Render chat interface"""
        st.header("💬 Chat with Finnie")
        
        # Display chat history
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
        
        # Chat input
        if prompt := st.chat_input("Ask me anything about finance..."):
            # Add user message
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)
            
            # Get assistant response
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    context = {
                        'user_profile': st.session_state.user_profile,
                        'portfolio': st.session_state.portfolio
                    }
                    response = self.orchestrator.process_query(prompt, context)
                    st.markdown(response)
            
            st.session_state.messages.append({"role": "assistant", "content": response})
    
    
    
    def render_portfolio_tab(self):
        """Render portfolio dashboard"""
        st.header("📊 Portfolio Dashboard")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader("Add Holdings")
            with st.form("add_holding"):
                ticker = st.text_input("Stock Symbol (e.g., AAPL)", max_chars=5)
                shares = st.number_input("Number of Shares", min_value=1, value=1)
                submitted = st.form_submit_button("Add to Portfolio")
                
                if submitted and ticker:
                    st.session_state.portfolio[ticker.upper()] = shares
                    st.success(f"Added {shares} shares of {ticker.upper()}")
                    st.rerun()
        
        with col2:
            st.subheader("Current Holdings")
            if st.session_state.portfolio:
                for symbol, shares in st.session_state.portfolio.items():
                    col_a, col_b = st.columns([3, 1])
                    col_a.write(f"**{symbol}**: {shares} shares")
                    if col_b.button("❌", key=f"del_{symbol}"):
                        del st.session_state.portfolio[symbol]
                        st.rerun()
            else:
                st.info("No holdings yet. Add some stocks!")
        
        # Portfolio Analysis
        if st.session_state.portfolio:
            st.subheader("Portfolio Analysis")
            
            portfolio_data = []
            total_value = 0
            
            for symbol, shares in st.session_state.portfolio.items():
                data = MarketDataProvider.get_stock_info(symbol)
                if 'error' not in data:
                    value = data['price'] * shares
                    total_value += value
                    portfolio_data.append({
                        'Symbol': symbol,
                        'Shares': shares,
                        'Price': f"${data['price']:.2f}",
                        'Value': f"${value:,.2f}",
                        'Change': f"{data['change_percent']:.2f}%",
                        'Sector': data['sector']
                    })
            
            # Display metrics
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Portfolio Value", f"${total_value:,.2f}")
            with col2:
                st.metric("Number of Holdings", len(st.session_state.portfolio))
            with col3:
                sectors = set([d['Sector'] for d in portfolio_data if d['Sector'] != 'N/A'])
                st.metric("Sector Diversity", len(sectors))
            
            # Portfolio table
            st.dataframe(portfolio_data, use_container_width=True)
            def safe_float(value, default=0.0):
                try:
                    if value is None or value == 'N/A':
                        return default
                    return float(value)
                except:
                    return default
            # Allocation chart
            if portfolio_data:
                # fig = go.Figure(data=[go.Pie(
                #     labels=[d['Symbol'] for d in portfolio_data],
                #     values=[float(d['Value'].replace(', '').replace(',', '')) for d in portfolio_data],
                #     hole=.3
                # )])
                fig = go.Figure(data=[
                    go.Pie(
                    labels=[d['Symbol'] for d in portfolio_data],
                    values=[safe_float(d['Value'].replace(',', '')) for d in portfolio_data],
                    hole=0.3
                    )
                ])
                fig.update_layout(title="Portfolio Allocation")
                st.plotly_chart(fig, use_container_width=True)
            
            # Get AI analysis
            if st.button("Get AI Portfolio Analysis"):
                with st.spinner("Analyzing your portfolio..."):
                    context = {
                        'portfolio': st.session_state.portfolio,
                        'user_profile': st.session_state.user_profile
                    }
                    analysis = self.orchestrator.process_query(
                        "Analyze my portfolio allocation and provide recommendations",
                        context
                    )
                    st.write(analysis)
    
    def render_market_tab(self):
        """Render market trends dashboard"""
        st.header("📈 Market Trends")
        
        # Market indices
        st.subheader("Major Indices")
        trends = MarketDataProvider.get_market_trends()
        
        cols = st.columns(4)
        for idx, (name, data) in enumerate(trends.items()):
            with cols[idx]:
                if 'error' not in data:
                    st.metric(
                        name,
                        f"${data['price']:,.2f}",
                        f"{data['change_percent']:.2f}%"
                    )
                else:
                    st.metric(name, "N/A")
        
        # Stock lookup
        st.subheader("Stock Lookup")
        ticker_search = st.text_input("Enter stock symbol (e.g., TSLA, MSFT)")
        
        if ticker_search:
            with st.spinner(f"Fetching data for {ticker_search.upper()}..."):
                stock_info = MarketDataProvider.get_stock_info(ticker_search.upper())
                
                if 'error' not in stock_info:
                    col1, col2 = st.columns([2, 1])
                    
                    with col1:
                        st.subheader(f"{stock_info['name']} ({stock_info['symbol']})")
                        
                        # Price metrics
                        metric_cols = st.columns(3)
                        with metric_cols[0]:
                            st.metric("Price", f"${stock_info['price']:.2f}", 
                                     f"{stock_info['change_percent']:.2f}%")
                        with metric_cols[1]:
                            st.metric("Volume", f"{stock_info['volume']:,}")
                        with metric_cols[2]:
                            st.metric("Market Cap", f"${stock_info['market_cap']/1e9:.2f}B")
                        
                        # Additional info
                        st.write(f"**Sector:** {stock_info['sector']}")
                        st.write(f"**Industry:** {stock_info['industry']}")
                        st.write(f"**P/E Ratio:** {stock_info['pe_ratio']}")
                        st.write(f"**52-Week Range:** ${stock_info['week_52_low']:.2f} - ${stock_info['week_52_high']:.2f}")
                    
                    with col2:
                        # Historical chart
                        hist_data = MarketDataProvider.get_historical_data(ticker_search.upper(), "3mo")
                        if not hist_data.empty:
                            fig = go.Figure()
                            fig.add_trace(go.Scatter(
                                x=hist_data.index,
                                y=hist_data['Close'],
                                mode='lines',
                                name='Close Price',
                                line=dict(color='#1f77b4', width=2)
                            ))
                            fig.update_layout(
                                title=f"{ticker_search.upper()} - 3 Month Price",
                                xaxis_title="Date",
                                yaxis_title="Price ($)",
                                height=300
                            )
                            st.plotly_chart(fig, use_container_width=True)
                    
                    # AI Analysis
                    if st.button(f"Get AI Analysis for {ticker_search.upper()}"):
                        with st.spinner("Generating analysis..."):
                            analysis = self.orchestrator.process_query(
                                f"Analyze {ticker_search.upper()} stock",
                                {'user_profile': st.session_state.user_profile}
                            )
                            st.write(analysis)
                else:
                    st.error(stock_info['error'])
    
    def render_settings_sidebar(self):
        """Render settings in sidebar"""
        with st.sidebar:
            st.header("⚙️ Settings")
            
            st.subheader("User Profile")
            
            risk_tolerance = st.select_slider(
                "Risk Tolerance",
                options=['conservative', 'moderate', 'aggressive'],
                value=st.session_state.user_profile['risk_tolerance']
            )
            
            experience_level = st.selectbox(
                "Experience Level",
                ['beginner', 'intermediate', 'advanced'],
                index=['beginner', 'intermediate', 'advanced'].index(
                    st.session_state.user_profile['experience_level']
                )
            )
            
            if st.button("Save Profile"):
                st.session_state.user_profile = {
                    'risk_tolerance': risk_tolerance,
                    'experience_level': experience_level
                }
                st.success("Profile updated!")
            
            st.divider()
            
            # Quick actions
            st.subheader("Quick Actions")
            if st.button("Clear Chat History"):
                st.session_state.messages = []
                st.rerun()
            
            if st.button("Reset Portfolio"):
                st.session_state.portfolio = {}
                st.rerun()
            
            st.divider()
            
            # System info
            st.subheader("System Status")
            st.success("✓ All systems operational")
            st.info(f"Knowledge Base: {len(FINANCIAL_KNOWLEDGE)} categories")
            st.info(f"Active Agents: 4")

            st.divider()
            st.subheader("🔍 RAG System Check")
            
            if st.button("Test RAG"):
                if 'vector_store' in st.session_state:
                    # test_query = "dollar-cost averaging"
                    test_query = "financial investing and market basics"
                    results = st.session_state.vector_store.search(test_query, k=6)
                    
                    if results:
                        st.success(f"✅ RAG Working! Found {len(results)} results")
                        for i, result in enumerate(results, 1):
                            cat = result.get('metadata', {}).get('category', 'Unknown')
                            content_preview = result.get('content', '')[:100]
                            st.write(f"**{i}. Category:** {cat}")
                            with st.expander("Preview"):
                                st.text(content_preview + "...")
                    else:
                        st.error("❌ RAG returned no results")
                        st.warning("Try rebuilding the vector store")
                        
                        if st.button("🔄 Rebuild Vector Store"):
                            with st.spinner("Rebuilding..."):
                                st.session_state.vector_store.build_knowledge_base(FINANCIAL_KNOWLEDGE)
                                st.success("✅ Rebuilt! Test again.")
                else:
                    st.error("❌ Vector store not initialized")
    
    def run(self):
        """Run the Streamlit app"""
        st.set_page_config(
            page_title="Finnie - AI Finance Assistant",
            page_icon="🤖",
            layout="wide",
            initial_sidebar_state="expanded"
        )
        
        # Header
        st.title("🤖 Finnie - Your AI Finance Assistant")
        st.markdown("*Intelligent multi-agent system for personalized financial guidance*")
        
        # Render sidebar
        self.render_settings_sidebar()
        
        # Main tabs
        tab1, tab2, tab3 = st.tabs(["💬 Chat", "📊 Portfolio", "📈 Market Trends"])
        
        with tab1:
            self.render_chat_tab()
        
        with tab2:
            self.render_portfolio_tab()
        
        with tab3:
            self.render_market_tab()

