# ============================================================================
# FILE 5: agents.py - Specialized AI Agents
# ============================================================================

from config import Config
from langchain.chat_models import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from typing import Dict, Any

from market_data import MarketDataProvider
from vector_store import VectorStoreManager

class BaseAgent:
    """Base class for all agents"""
    
    def __init__(self, config: Config, vector_store: VectorStoreManager):
        self.config = config
        self.vector_store = vector_store
        # print("in agents init --- > ", config.OPENAI_API_KEY)
        self.llm = ChatOpenAI(
            model=config.LLM_MODEL,
            temperature=config.TEMPERATURE,
            openai_api_key=config.OPENAI_API_KEY
        )
    
    def get_context(self, query: str) -> str:
        """Retrieve relevant context from vector store"""
        results = self.vector_store.search(query, k=3)

        # DEBUG: Print search results
        print(f"\n🔍 Vector Store Search Results for: '{query}'")
        print(f"Found {len(results)} chunks:")
        for i, result in enumerate(results, 1):
            category = result.get('metadata', {}).get('category', 'Unknown')
            score = result.get('score', 0)
            preview = result.get('content', '')[:100]
            print(f"  {i}. Category: {category} | Score: {score:.4f}")
            print(f"     Preview: {preview}...\n")

        context = "\n\n".join([r['content'] for r in results])
        return context
    
    def process(self, query: str, context: Dict[str, Any] = None) -> str:
        """Process query - to be implemented by subclasses"""
        raise NotImplementedError

class FinancialAdvisorAgent(BaseAgent):
    """Provides personalized financial advice"""
    
    def process(self, query: str, context: Dict[str, Any] = None) -> str:
        try:
            rag_context = self.get_context(query)
            user_profile = context.get('user_profile', {}) if context else {}
            
            prompt = ChatPromptTemplate.from_messages([
                ("system", """You are Finnie, an expert financial advisor. 
                
                Provide personalized, accurate financial advice based on:
                1. User's question
                2. Retrieved knowledge base context
                3. User profile (risk tolerance, goals, experience level)
                
                Be clear, encouraging and compliance-conscious. Avoid jargon.
                Always include a disclaimer that this is educational content.
                
                Knowledge Context:
                {context}
                
                User Profile:
                Risk Tolerance: {risk_tolerance}
                Experience Level: {experience_level}
                """),
                ("user", "{query}")
            ])
            
            chain = prompt | self.llm
            response = chain.invoke({
                'query': query,
                'context': rag_context,
                'risk_tolerance': user_profile.get('risk_tolerance', 'moderate'),
                'experience_level': user_profile.get('experience_level', 'beginner')
            })
            
            return response.content + "\n\n*This is educational content and not financial advice.*"
            
        except Exception as e:
            return f"I apologize, but I encountered an error processing your request. Please try rephrasing your question. Error: {str(e)}"

class PortfolioAnalystAgent(BaseAgent):
    """Analyzes portfolio performance and allocation"""
    
    def process(self, query: str, context: Dict[str, Any] = None) -> str:
        try:
            portfolio = context.get('portfolio', {}) if context else {}
            
            if not portfolio:
                return "I don't have any portfolio data to analyze. Please add some holdings first!"
            
            # Fetch current data for portfolio holdings
            portfolio_analysis = []
            total_value = 0
            
            for symbol, shares in portfolio.items():
                data = MarketDataProvider.get_stock_info(symbol)
                if 'error' not in data:
                    value = data['price'] * shares
                    total_value += value
                    portfolio_analysis.append({
                        'symbol': symbol,
                        'shares': shares,
                        'price': data['price'],
                        'value': value,
                        'change_percent': data['change_percent']
                    })
            
            # Create analysis
            analysis_text = f"Portfolio Analysis (Total Value: ${total_value:,.2f})\n\n"
            
            for item in portfolio_analysis:
                allocation = (item['value'] / total_value) * 100
                analysis_text += f"• {item['symbol']}: {item['shares']} shares @ ${item['price']:.2f}\n"
                analysis_text += f"  Value: ${item['value']:,.2f} ({allocation:.1f}% of portfolio)\n"
                analysis_text += f"  Change: {item['change_percent']:.2f}%\n\n"
            
            # Get LLM insights
            prompt = ChatPromptTemplate.from_messages([
                ("system", """You are a portfolio analyst. Analyze the portfolio data and provide:
                1. Diversification assessment
                2. Risk evaluation
                3. Suggested improvements
                4. Sector allocation insights
                
                Be specific and actionable"""),
                ("user", "Portfolio data:\n{portfolio_data}\n\nQuestion: {query}")
            ])
            
            chain = prompt | self.llm
            response = chain.invoke({
                'portfolio_data': analysis_text,
                'query': query
            })
            
            return analysis_text + "\n" + response.content
            
        except Exception as e:
            return f"Error analyzing portfolio: {str(e)}"

class MarketResearchAgent(BaseAgent):
    """Provides market research and stock analysis"""
    
    def process(self, query: str, context: Dict[str, Any] = None) -> str:
        try:
            # Extract ticker if mentioned (avoid common words)
            import re
            common_words = {'HOW', 'WHAT', 'WHY', 'WHEN', 'WHERE', 'WHO', 'CAN', 'SHOULD',
                          'WILL', 'DOES', 'ARE', 'THE', 'AND', 'FOR', 'WITH', 'ABOUT'}
            ticker_match = re.search(r'\b[A-Z]{1,5}\b', query.upper())
            ticker = None
            if ticker_match and ticker_match.group(0) not in common_words:
                ticker = ticker_match.group(0)
            
            research_data = ""
            
            if ticker:
                stock_info = MarketDataProvider.get_stock_info(ticker)
                if 'error' not in stock_info:
                    research_data = f"""
                                    Stock: {stock_info['name']} ({stock_info['symbol']})
                                    Current Price: ${stock_info['price']:.2f}
                                    Change: {stock_info['change']:.2f} ({stock_info['change_percent']:.2f}%)
                                    Market Cap: ${stock_info['market_cap']:,.0f}
                                    P/E Ratio: {stock_info['pe_ratio']}
                                    52-Week Range: ${stock_info['week_52_low']:.2f} - ${stock_info['week_52_high']:.2f}
                                    Sector: {stock_info['sector']}
                                    Industry: {stock_info['industry']}
                                    """
            
            rag_context = self.get_context(query)
            
            prompt = ChatPromptTemplate.from_messages([
                ("system", """You are a market research analyst. Provide insightful analysis using:
                1. Real-time market data
                2. Financial knowledge base
                3. Current market context
                  
                Be objective and data-driven. Explain implications clearly.
                
                Knowledge Context:
                {context}"""),
                ("user", "Market Data:\n{market_data}\n\nQuestion: {query}")
            ])
            
            chain = prompt | self.llm
            response = chain.invoke({
                'query': query,
                'context': rag_context,
                'market_data': research_data if research_data else "General market inquiry"
            })
            
            result = ""
            if research_data:
                result += research_data + "\n"
            result += response.content
            
            return result
            
        except Exception as e:
            return f"Error conducting market research: {str(e)}"

class EducationalAgent(BaseAgent):
    """Teaches financial concepts in simple terms"""
    
    def process(self, query: str, context: Dict[str, Any] = None) -> str:
        try:
            rag_context = self.get_context(query)
            user_level = context.get('user_profile', {}).get('experience_level', 'beginner') if context else 'beginner'

            # DEBUG: Print retrieved context
            print("\n" + "="*60)
            print("🔍 RAG RETRIEVAL DEBUG")
            print("="*60)
            print(f"Query: {query}")
            print(f"\nRetrieved Context ({len(rag_context)} chars):")
            print(rag_context)
            print("="*60 + "\n")

            prompt = ChatPromptTemplate.from_messages([
                ("system", """You are Finnie, a friendly financial educator.
                
                CRITICAL INSTRUCTION: You MUST use specific examples, numbers, and calculations from the Knowledge Base Context below. DO NOT give generic explanations.
                
                Explain financial concepts clearly based on user's experience level.
                - For beginners: Use simple language, analogies, examples
                - For intermediate: Include more technical details
                - For advanced: Provide in-depth analysis
                
                Always:
                - Break down jargon
                - Use real-world examples
                - Encourage questions
                - Build confidence
                
                Knowledge Context:
                {context}
                
                User Level: {user_level}"""),
                ("user", "{query}")
            ])
            
            chain = prompt | self.llm
            response = chain.invoke({
                'query': query,
                'context': rag_context,
                'user_level': user_level
            })
            
            return response.content + "\n\n💡 Have more questions? I'm here to help you learn!"
            
        except Exception as e:
            return f"Error providing educational content: {str(e)}"
