
# ============================================================================
# FILE 6: orchestrator.py - LangGraph Multi-Agent Orchestration
# ============================================================================

from typing import Any, Dict, TypedDict, Annotated, Sequence
from agents import EducationalAgent, FinancialAdvisorAgent, MarketResearchAgent, PortfolioAnalystAgent
from config import Config
from langgraph.graph import StateGraph, END
import operator

from vector_store import VectorStoreManager

class AgentState(TypedDict):
    """State passed between agents"""
    query: str
    context: Dict[str, Any]
    agent_route: str
    response: str
    iteration: int
    error: str

class AgentOrchestrator:
    """Orchestrates multiple agents using LangGraph"""
    
    def __init__(self, config: Config, vector_store: VectorStoreManager):
        self.config = config
        self.vector_store = vector_store
        
        # Initialize agents
        self.financial_advisor = FinancialAdvisorAgent(config, vector_store)
        self.portfolio_analyst = PortfolioAnalystAgent(config, vector_store)
        self.market_researcher = MarketResearchAgent(config, vector_store)
        self.educator = EducationalAgent(config, vector_store)
        
        # Build graph
        self.graph = self._build_graph()
    
    def _route_query(self, state: AgentState) -> str:
        """Route query to appropriate agent"""
        query = state['query'].lower()
        
        # Routing logic
        if any(word in query for word in ['teach', 'explain', 'what is', 'how does', 'learn']):
            return 'educator'
        elif any(word in query for word in ['portfolio', 'holdings', 'allocation', 'diversification']):
            return 'portfolio_analyst'
        elif any(word in query for word in ['stock', 'market', 'price', 'ticker', 'trend']):
            return 'market_researcher'
        else:
            return 'financial_advisor'
    
    def _supervisor_node(self, state: AgentState) -> AgentState:
        """Supervisor determines routing"""
        route = self._route_query(state)
        state['agent_route'] = route
        state['iteration'] = state.get('iteration', 0) + 1
        return state
    
    def _financial_advisor_node(self, state: AgentState) -> AgentState:
        """Financial advisor agent node"""
        try:
            response = self.financial_advisor.process(state['query'], state['context'])
            state['response'] = response
        except Exception as e:
            state['error'] = str(e)
            state['response'] = "I apologize, but I encountered an issue. Please try again."
        return state
    
    def _portfolio_analyst_node(self, state: AgentState) -> AgentState:
        """Portfolio analyst agent node"""
        try:
            response = self.portfolio_analyst.process(state['query'], state['context'])
            state['response'] = response
        except Exception as e:
            state['error'] = str(e)
            state['response'] = "I had trouble analyzing the portfolio. Please check your data."
        return state
    
    def _market_researcher_node(self, state: AgentState) -> AgentState:
        """Market researcher agent node"""
        try:
            response = self.market_researcher.process(state['query'], state['context'])
            state['response'] = response
        except Exception as e:
            state['error'] = str(e)
            state['response'] = "I couldn't fetch market data at the moment. Please try again."
        return state
    
    def _educator_node(self, state: AgentState) -> AgentState:
        """Educational agent node"""
        try:
            response = self.educator.process(state['query'], state['context'])
            state['response'] = response
        except Exception as e:
            state['error'] = str(e)
            state['response'] = "I had trouble explaining that. Could you rephrase your question?"
        return state
    
    def _build_graph(self):
        """Build LangGraph workflow"""
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("supervisor", self._supervisor_node)
        workflow.add_node("financial_advisor", self._financial_advisor_node)
        workflow.add_node("portfolio_analyst", self._portfolio_analyst_node)
        workflow.add_node("market_researcher", self._market_researcher_node)
        workflow.add_node("educator", self._educator_node)
        
        # Define edges
        workflow.set_entry_point("supervisor")
        
        # Conditional routing from supervisor
        workflow.add_conditional_edges(
            "supervisor",
            lambda state: state['agent_route'],
            {
                "financial_advisor": "financial_advisor",
                "portfolio_analyst": "portfolio_analyst",
                "market_researcher": "market_researcher",
                "educator": "educator"
            }
        )
        
        # All agents return to END
        workflow.add_edge("financial_advisor", END)
        workflow.add_edge("portfolio_analyst", END)
        workflow.add_edge("market_researcher", END)
        workflow.add_edge("educator", END)
        
        return workflow.compile()
    
        # Compile the graph
        # _agent_graph = workflow.compile()
        # print("LangGraph agent workflow built and compiled successfully!")

        # # Visualize the graph structure using print_ascii
        # print("\n--- Agent Graph Structure (ASCII) ---")
        # try:
        #     _agent_graph.get_graph().print_ascii()
        # except Exception as e_ascii:
        #     print(f"Could not print ASCII graph: {e_ascii}")
        #     print("(Ensure graphviz might be needed for some print_ascii features depending on LangGraph version)")
        #     print("-------------------------------------------")
        # return _agent_graph
    
    def process_query(self, query: str, context: Dict[str, Any] = None) -> str:
        """Process user query through agent system"""
        try:
            initial_state = AgentState(
                query=query,
                context=context or {},
                agent_route="",
                response="",
                iteration=0,
                error=""
            )
            
            result = self.graph.invoke(initial_state)
            
            return result['response']
            
        except Exception as e:
            return f"System error: {str(e)}\n\nPlease try rephrasing your question."

