from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from typing import List, Dict, Optional
import config

class BridgeAgent:
    def __init__(self):
        self.llm = ChatOllama(
            base_url=config.OLLAMA_BASE_URL,
            model=config.LLM_MODEL,
            temperature=0.5,
            num_ctx=1024,
            num_predict=200
        )
    
    def find_analogies(
        self,
        query: str,
        domain_knowledge: Dict[str, List[Dict]]
    ) -> Dict[str, any]:
        if len(domain_knowledge) < 2:
            return {
                "analogies_found": False,
                "reason": "Insufficient domains for analogy mapping (need at least 2)"
            }
        
        knowledge_text = self._format_knowledge_for_analogy(domain_knowledge)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an analogy expert. Your task is to identify structural, 
            functional, or conceptual analogies between different knowledge domains. Look for:
            1. Similar patterns or structures
            2. Functional equivalences
            3. Conceptual mappings
            4. Transferable principles
            
            For each analogy found, provide:
            - Domain A concept/pattern
            - Domain B concept/pattern
            - Type of analogy (structural/functional/conceptual)
            - Mapping explanation
            - Relevance to the original query
            
            If no valid analogies exist (similarity < threshold), respond with "No valid analogy found"."""), 
            ("human", """Original Query: {query}

Domain Knowledge:
{knowledge}

Identify analogical connections between these domains:""")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({
            "query": query,
            "knowledge": knowledge_text
        })
        
        if hasattr(response, 'content'):
            response = response.content
        elif hasattr(response, 'text'):
            response = response.text
        response = str(response)
        
        if "no valid analogy found" in response.lower():
            return {
                "analogies_found": False,
                "reason": "No valid analogies found below similarity threshold",
                "raw_response": response
            }
        
        analogies = self._parse_analogies(response)
        
        return {
            "analogies_found": True,
            "analogies": analogies,
            "raw_response": response
        }
    
    def _format_knowledge_for_analogy(self, domain_knowledge: Dict[str, List[Dict]]) -> str:
        formatted = []
        for domain, chunks in domain_knowledge.items():
            formatted.append(f"\n--- {domain.upper()} ---")
            for i, chunk in enumerate(chunks[:2], 1):
                text = chunk.get('text', '')[:300]
                formatted.append(f"{i}. {text}")
        return "\n".join(formatted)
    
    def _parse_analogies(self, response: str) -> List[Dict]:
        analogies = []
        lines = response.split('\n')
        current_analogy = {}
        
        for line in lines:
            line = line.strip()
            if not line:
                if current_analogy:
                    analogies.append(current_analogy)
                    current_analogy = {}
                continue
            if 'domain a' in line.lower() or 'domain 1' in line.lower():
                current_analogy['domain_a'] = line
            elif 'domain b' in line.lower() or 'domain 2' in line.lower():
                current_analogy['domain_b'] = line
            elif 'type' in line.lower() or 'analogy type' in line.lower():
                current_analogy['type'] = line
            elif 'mapping' in line.lower() or 'connection' in line.lower():
                current_analogy['mapping'] = line
        
        if current_analogy:
            analogies.append(current_analogy)
        
        if not analogies:
            analogies.append({
                "description": response,
                "type": "general"
            })
        
        return analogies
    
    def validate_analogy_quality(self, analogies: List[Dict]) -> bool:
        if not analogies:
            return False
        for analogy in analogies:
            if 'mapping' not in analogy and 'description' not in analogy:
                return False
        return True
