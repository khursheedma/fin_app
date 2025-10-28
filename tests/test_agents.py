# ============================================================================
# FILE 9: tests/test_agents.py - Unit Tests
# ============================================================================


from knowledge_base import FINANCIAL_KNOWLEDGE
from orchestraor import AgentOrchestrator
import pytest
from unittest.mock import Mock, patch
from agents import FinancialAdvisorAgent, PortfolioAnalystAgent
from config import Config
from vector_store import VectorStoreManager

from dotenv import load_dotenv
load_dotenv()
import os
print(os.getenv("OPENAI_API_KEY"))


@pytest.fixture
def mock_config():
    config = Mock(spec=Config)
    config.LLM_MODEL = "gpt-4-turbo-preview"
    config.EMBEDDING_MODEL="text-embedding-3-large"
    config.TEMPERATURE = 0.7
    # config.OPENAI_API_KEY = "test-key"
    config.OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    return config

@pytest.fixture
def mock_vector_store():
    return Mock(spec=VectorStoreManager)

def test_financial_advisor_initialization(mock_config, mock_vector_store):
    agent = FinancialAdvisorAgent(mock_config, mock_vector_store)
    assert agent.config == mock_config
    assert agent.vector_store == mock_vector_store

def test_portfolio_analyst_empty_portfolio(mock_config, mock_vector_store):
    agent = PortfolioAnalystAgent(mock_config, mock_vector_store)
    response = agent.process("Analyze my portfolio", {'portfolio': {}})
    assert "don't have any portfolio data" in response.lower()

def test_market_data_provider():
    from market_data import MarketDataProvider
    info = MarketDataProvider.get_stock_info("AAPL")
    assert 'symbol' in info or 'error' in info

def test_vector_store_search(mock_config):
    vs = VectorStoreManager(mock_config)
    vs.build_knowledge_base(FINANCIAL_KNOWLEDGE[:2])
    results = vs.search("What are stocks?", k=2)
    assert len(results) <= 2

def test_orchestrator_routing(mock_config, mock_vector_store):
    orchestrator = AgentOrchestrator(mock_config, mock_vector_store)
    state = {'query': 'explain what is a stock', 'context': {}}
    route = orchestrator._route_query(state)
    assert route == 'educator'

# Run tests with: pytest tests/test_agents.py -v --cov
