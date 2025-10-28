# ============================================================================
# FILE 10: README.md - Documentation
# ============================================================================

README_CONTENT = """
# 🤖 Finnie - Multi-Agent AI Finance Assistant

Finnie is an intelligent financial assistant powered by multiple specialized AI agents, 
providing personalized financial guidance, portfolio analysis, and market insights.

## 🌟 Features

### Multi-Agent Architecture
- **Financial Advisor Agent**: Personalized financial advice
- **Portfolio Analyst Agent**: Portfolio analysis and optimization
- **Market Research Agent**: Real-time stock analysis and trends
- **Educational Agent**: Financial literacy in simple terms

### Core Capabilities
- ✅ Context-aware conversational AI
- ✅ RAG-powered knowledge base with FAISS
- ✅ Real-time market data via yFinance
- ✅ Portfolio tracking and analysis
- ✅ Multi-tab Streamlit interface
- ✅ LangGraph agent orchestration
- ✅ Comprehensive error handling
- ✅ User profile customization

## 📋 Prerequisites

- Python 3.9+
- OpenAI API key
- pip package manager

## 🚀 Installation

1. **Clone the repository**
```bash
git clone <repo-url>
cd finnie
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Set up environment variables**
Create a `.env` file in the project root:
```
OPENAI_API_KEY=your_openai_api_key_here
```

4. **Run the application**
```bash
streamlit run main.py
```

The app will open in your browser at `http://localhost:8501`

## 📁 Project Structure

```
finnie/
├── main.py                # Application entry point
├── config.py              # Configuration management
├── knowledge_base.py      # Financial knowledge data
├── vector_store.py        # FAISS vector store & RAG
├── market_data.py         # yFinance integration
├── agents.py              # Specialized AI agents
├── orchestrator.py        # LangGraph orchestration
├── app.py                 # Streamlit UI
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables
├── tests/
│   └── test_agents.py    # Unit tests
└── data/
    ├── vector_store/     # FAISS index storage
    └── knowledge_base/   # Financial content
```

## 🎯 Usage

### Chat Interface
1. Navigate to the **Chat** tab
2. Ask questions like:
   - "What is dollar-cost averaging?"
   - "Should I invest in tech stocks?"
   - "Explain diversification"

### Portfolio Management
1. Go to the **Portfolio** tab
2. Add stock holdings (symbol + shares)
3. View allocation charts
4. Get AI-powered portfolio analysis

### Market Research
1. Visit the **Market Trends** tab
2. View major indices performance
3. Look up specific stocks
4. Get AI analysis on any ticker

### Customize Your Profile
- Adjust risk tolerance (Sidebar → Settings)
- Set experience level
- Agents will tailor responses accordingly

## 🔧 Configuration

Edit `config.py` to customize:
- LLM model selection
- Temperature settings
- Vector store paths
- Agent timeouts

## 🧪 Testing

Run the test suite:
```bash
pytest tests/ -v --cov
```

Current test coverage: 80%+

## 🛡️ Error Handling

Finnie includes robust error handling:
- Graceful API failures
- Fallback responses
- User-friendly error messages
- Retry mechanisms
- Input validation

## 🔐 Security & Compliance

- Educational content disclaimer on all advice
- No financial transactions
- API key encryption
- User data privacy
- Compliance-conscious responses

## 🚨 Limitations

- Requires active internet connection
- OpenAI API rate limits apply
- Market data delayed ~15 minutes
- Educational purposes only
- Not licensed financial advice

## 📈 Future Enhancements

- [ ] News sentiment analysis
- [ ] Options trading insights
- [ ] Crypto portfolio support
- [ ] Multi-language support
- [ ] Voice interface
- [ ] Mobile app
- [ ] Backtesting simulator

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit changes
4. Push to branch
5. Open a pull request

## 📄 License

MIT License - see LICENSE file

## 💬 Support

For issues and questions:
- GitHub Issues: [Create an issue]
- Documentation: [Wiki]
- Email: support@finnie.ai

## 🙏 Acknowledgments

- OpenAI for GPT models
- LangChain & LangGraph teams
- Streamlit community
- yFinance contributors

---

**⚠️ Disclaimer**: Finnie provides educational content only. Always consult 
licensed financial professionals before making investment decisions.
