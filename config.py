# ============================================================================
# FILE 1: config.py - Configuration Management
# ============================================================================

import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Central configuration for Finnie"""
    
    # API Keys
    # OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "--")
    
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    # print("openai api key --->",OPENAI_API_KEY)

    # Model Configuration
    LLM_MODEL = "gpt-4-turbo-preview"
    EMBEDDING_MODEL = "text-embedding-3-small"
    TEMPERATURE = 0.7
    
    # Vector Store
    VECTOR_STORE_PATH = "./data/vector_store"
    KNOWLEDGE_BASE_PATH = "./data/knowledge_base"
    
    # Agent Configuration
    MAX_ITERATIONS = 5
    AGENT_TIMEOUT = 30
    
    # Portfolio
    DEFAULT_PORTFOLIO = {}
    
    @classmethod
    def validate(cls):
        """Validate required configurations"""
        if not cls.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY not set in environment")
        return True

