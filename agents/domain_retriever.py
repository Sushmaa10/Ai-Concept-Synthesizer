from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from typing import List, Dict
import config
from utils.vector_db import get_vector_db
from utils.domain_inference import clean_domain_name, infer_domain_from_text

class DomainRetrieverAgent:
    def __init__(self):
        self.llm = ChatOllama(
            base_url=config.OLLAMA_BASE_URL,
            model=config.LLM_MODEL,
            temperature=0.3,
            num_ctx=1024,
            num_predict=100
        )
        self.vector_db = get_vector_db()
    
    def identify_domains(self, query: str) -> List[str]:
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a domain identification expert. Given a problem or query, 
            identify 2-3 diverse, specific knowledge domains that might contain relevant information or 
            analogies. Use specific domain names like "Cybersecurity", "Artificial Intelligence", 
            "Network Management", "Cloud Computing", "Data Science", "Biology", "Physics", etc.
            Do NOT use generic names like "general" or "technology". Return only domain names, one per line.
            Do NOT include any instruction text or explanations."""),
            ("human", "Query: {query}\n\nIdentify 2-3 specific domains (one per line, no explanations):")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({"query": query})

        if hasattr(response, 'content'):
            response = response.content
        elif hasattr(response, 'text'):
            response = response.text
        response = str(response)
        
        lines = response.strip().split('\n')
        domains = []
        
        for line in lines:
            line = line.strip()
            if not line or line.startswith('#') or line.startswith('*'):
                continue
            line = line.replace('Here are', '').replace('here are', '')
            line = line.replace('diverse knowledge domains', '').replace('domains:', '').replace('Domains:', '')
            line = line.replace('1.', '').replace('2.', '').replace('3.', '').replace('-', '').replace('•', '')
            line = line.strip()
            if any(word in line.lower() for word in ['identify', 'query', 'problem', 'diverse', 'knowledge', 
                                                      'specific', 'return', 'include', 'explanation']):
                continue
            if line and len(line.split()) <= 4 and len(line) > 2:
                cleaned = clean_domain_name(line)
                if cleaned.lower() in ["general", "technology", "tech"]:
                    inferred = infer_domain_from_text(query)
                    if inferred:
                        cleaned = inferred
                domains.append(cleaned)
        
        seen = set()
        unique_domains = []
        for domain in domains:
            domain_lower = domain.lower()
            if domain_lower not in seen and domain_lower not in ["general", "generic", "common"]:
                seen.add(domain_lower)
                unique_domains.append(domain)
        
        unique_domains = unique_domains[:config.MAX_DOMAINS_TO_RETRIEVE]
        
        if not unique_domains:
            inferred = infer_domain_from_text(query)
            if inferred:
                unique_domains = [inferred]
            else:
                inferred_domains = []
                if any(kw in query.lower() for kw in ["ai", "artificial intelligence", "machine learning", "neural", "generative"]):
                    inferred_domains.append("Artificial Intelligence")
                if any(kw in query.lower() for kw in ["security", "cyber", "threat", "zero-trust", "access control"]):
                    inferred_domains.append("Cybersecurity")
                if any(kw in query.lower() for kw in ["network", "routing", "protocol"]):
                    inferred_domains.append("Network Management")
                if inferred_domains:
                    unique_domains = inferred_domains[:config.MAX_DOMAINS_TO_RETRIEVE]
                else:
                    unique_domains = ["Technology"]
        
        return unique_domains
    
    def retrieve_domain_knowledge(self, query: str, domain: str) -> List[Dict]:
        results = self.vector_db.search_by_domain(
            query=query,
            domain=domain,
            n_results=config.MAX_CHUNKS_PER_DOMAIN
        )
        
        if not results:
            enhanced_query = f"{query} {domain}"
            results = self.vector_db.search(
                query=enhanced_query,
                n_results=config.MAX_CHUNKS_PER_DOMAIN
            )
        
        if not results:
            results = self.vector_db.search(
                query=query,
                n_results=config.MAX_CHUNKS_PER_DOMAIN
            )
        
        filtered_results = [
            r for r in results 
            if r.get('distance') is None or (1 - r['distance']) >= config.DOMAIN_SIMILARITY_THRESHOLD
        ]
        
        return filtered_results
    
    def retrieve_all_domains(self, query: str, query_context: str = None) -> Dict[str, List[Dict]]:
        domains = self.identify_domains(query)
        domain_knowledge = {}
        
        if query_context:
            relevant_chunks = self.vector_db.search(
                query=query,
                n_results=config.MAX_CHUNKS_PER_DOMAIN * len(domains) if domains else config.MAX_CHUNKS_PER_DOMAIN
            )

            if relevant_chunks:
                for chunk in relevant_chunks:
                    chunk_domain = chunk.get('metadata', {}).get('domain', 'general')
                    if chunk_domain not in domain_knowledge:
                        domain_knowledge[chunk_domain] = []
                    domain_knowledge[chunk_domain].append(chunk)
        
        for domain in domains:
            knowledge = self.retrieve_domain_knowledge(query, domain)
            if knowledge:
                if domain not in domain_knowledge:
                    domain_knowledge[domain] = []
                existing_texts = {chunk.get('text', '')[:50] for chunk in domain_knowledge.get(domain, [])}
                for chunk in knowledge:
                    if chunk.get('text', '')[:50] not in existing_texts:
                        domain_knowledge[domain].append(chunk)
            elif domain not in domain_knowledge:
                domain_knowledge[domain] = [{
                    'text': f"Domain: {domain}. Query context: {query}",
                    'metadata': {'domain': domain, 'source': 'LLM-generated', 'note': 'No vector DB data found'}
                }]

        if not domain_knowledge and domains:
            domain_knowledge[domains[0]] = [{
                'text': f"Query context: {query}",
                'metadata': {'domain': domains[0], 'source': 'LLM-generated', 'note': 'No vector DB data found'}
            }]
        
        return domain_knowledge
    
    def format_domain_knowledge(self, domain_knowledge: Dict[str, List[Dict]]) -> str:
        formatted = []
        for domain, chunks in domain_knowledge.items():
            formatted.append(f"\n=== Domain: {domain} ===\n")
            for i, chunk in enumerate(chunks, 1):
                text = chunk.get('text', '')
                metadata = chunk.get('metadata', {})
                source = metadata.get('source', 'Unknown')
                formatted.append(f"\n[Chunk {i} - Source: {source}]\n{text}\n")
        return "\n".join(formatted)
