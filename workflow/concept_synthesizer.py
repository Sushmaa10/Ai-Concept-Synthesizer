from typing import TypedDict
from langgraph.graph import StateGraph, END
from agents.domain_retriever import DomainRetrieverAgent
from agents.bridge_agent import BridgeAgent
from agents.synthesizer_agent import SynthesizerAgent

class SynthesizerState(TypedDict):
    query: str
    domains: list
    domain_knowledge: dict
    analogies: dict
    concepts: dict
    query_context: str
    uses_uploaded_docs: bool
    error: str

class ConceptSynthesizerWorkflow:
    def __init__(self):
        self.domain_retriever = DomainRetrieverAgent()
        self.bridge_agent = BridgeAgent()
        self.synthesizer_agent = SynthesizerAgent()
        self.workflow = self._build_workflow()
    
    def _build_workflow(self) -> StateGraph:
        workflow = StateGraph(SynthesizerState)
        workflow.add_node("retrieve_domains", self._retrieve_domains)
        workflow.add_node("find_analogies", self._find_analogies)
        workflow.add_node("synthesize_concepts", self._synthesize_concepts)
        workflow.set_entry_point("retrieve_domains")
        workflow.add_edge("retrieve_domains", "find_analogies")
        workflow.add_edge("find_analogies", "synthesize_concepts")
        workflow.add_edge("synthesize_concepts", END)
        return workflow.compile()
    
    def _retrieve_domains(self, state: SynthesizerState) -> SynthesizerState:
        try:
            query = state["query"]
            query_context = state.get("query_context", "")
            if query_context:
                domain_knowledge = self.domain_retriever.retrieve_all_domains(
                    query, 
                    query_context=query_context
                )
            else:
                domain_knowledge = self.domain_retriever.retrieve_all_domains(query)
            domains = list(domain_knowledge.keys())
            return {
                **state,
                "domains": domains,
                "domain_knowledge": domain_knowledge
            }
        except Exception as e:
            return {
                **state,
                "error": f"Domain retrieval error: {str(e)}"
            }
    
    def _find_analogies(self, state: SynthesizerState) -> SynthesizerState:
        try:
            query = state["query"]
            domain_knowledge = state.get("domain_knowledge", {})
            if not domain_knowledge:
                return {
                    **state,
                    "analogies": {
                        "analogies_found": False,
                        "reason": "No domain knowledge available"
                    }
                }
            analogies = self.bridge_agent.find_analogies(query, domain_knowledge)
            return {
                **state,
                "analogies": analogies
            }
        except Exception as e:
            return {
                **state,
                "analogies": {
                    "analogies_found": False,
                    "reason": f"Analogy finding error: {str(e)}"
                }
            }
    
    def _synthesize_concepts(self, state: SynthesizerState) -> SynthesizerState:
        try:
            query = state["query"]
            domain_knowledge = state.get("domain_knowledge", {})
            analogies = state.get("analogies", {})
            query_context = state.get("query_context", "")
            concepts = self.synthesizer_agent.synthesize_concept(
                query,
                domain_knowledge,
                analogies,
                query_context=query_context
            )
            return {
                **state,
                "concepts": concepts
            }
        except Exception as e:
            return {
                **state,
                "concepts": {
                    "error": f"Synthesis error: {str(e)}"
                }
            }
    
    def process_query(self, query: str, progress_callback=None, query_context: str = None) -> dict:
        uses_uploaded_docs = query_context is not None and len(query_context.strip()) > 0
        initial_state = {
            "query": query,
            "domains": [],
            "domain_knowledge": {},
            "analogies": {},
            "concepts": {},
            "query_context": query_context or "",
            "uses_uploaded_docs": uses_uploaded_docs,
            "error": None
        }
        try:
            if progress_callback:
                progress_callback("retrieve_domains", 10, "Identifying relevant domains...")
            state_after_domains = self._retrieve_domains(initial_state)
            if state_after_domains.get("error"):
                return state_after_domains
            if progress_callback:
                progress_callback("find_analogies", 40, "Finding analogical connections...")
            state_after_analogies = self._find_analogies(state_after_domains)
            if progress_callback:
                progress_callback("synthesize_concepts", 70, "Synthesizing hybrid concepts...")
            final_state = self._synthesize_concepts(state_after_analogies)
            if progress_callback:
                progress_callback("complete", 100, "Processing complete!")
            return final_state
        except Exception as e:
            return {
                **initial_state,
                "error": f"Workflow error: {str(e)}"
            }
