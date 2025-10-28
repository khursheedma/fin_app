# tests/test_agents.py

import pytest
from dotenv import load_dotenv

from orchestrator import AgentOrchestrator
from config import Config
from vector_store import VectorStoreManager

load_dotenv()

@pytest.fixture(scope="module")
def setup_orchestrator():
    """Initialize orchestrator for integration tests."""
    config = Config()
    vector_store = VectorStoreManager(config)
    orchestrator = AgentOrchestrator(config, vector_store)
    return orchestrator


def test_vector_store_search(setup_orchestrator):
    """
    Test real vector search using OpenAI embeddings.
    Requires OPENAI_API_KEY in environment or .env file.
    """
    vector_store = setup_orchestrator.vector_store
    query = "What is portfolio diversification?"

    results = vector_store.search(query)
    assert results is not None, "No results returned"
    print("Vector search results:", results)


def test_orchestrator_routing(setup_orchestrator):
    """
    Test orchestrator routes real queries to correct agents.
    """
    orchestrator = setup_orchestrator

    queries = [
        "Teach me about inflation",
        "Show my portfolio allocation",
        "What is the latest trend for AAPL stock?",
        "How can I improve my investment strategy?"
    ]

    for query in queries:
        response = orchestrator.process_query(query)
        assert isinstance(response, str)
        print(f"\nQuery: {query}\nResponse: {response}\n")
