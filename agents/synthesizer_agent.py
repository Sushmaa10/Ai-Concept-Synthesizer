from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from typing import List, Dict
import config
import json
import re
from utils.domain_inference import infer_domains_from_concept, clean_domain_name

class SynthesizerAgent:
    def __init__(self):
        self.llm = ChatOllama(
            base_url=config.OLLAMA_BASE_URL,
            model=config.LLM_MODEL,
            temperature=0.7,
            num_ctx=1024,
            num_predict=500
        )
    
    def synthesize_concept(
        self,
        query: str,
        domain_knowledge: Dict[str, List[Dict]],
        analogies: Dict[str, any],
        query_context: str = None
    ) -> Dict[str, any]:
        knowledge_text = self._format_knowledge_for_synthesis(domain_knowledge)
        analogy_text = self._format_analogies(analogies)
        
        context_section = ""
        if query_context and query_context.strip():
            context_section = f"\n\nRelevant Context from Uploaded Documents:\n{query_context[:2000]}\n"
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an innovation synthesizer. Your task is to create exactly 5 distinct, 
            novel hybrid solution concepts by combining insights from multiple domains.
            
            CRITICAL FORMATTING RULES:
            1. Generate EXACTLY 5 concepts, numbered 1-5
            2. Each concept must have:
               - A clear, complete descriptive name (e.g., "Adaptive Neural Network System", "Graph-Based Anomaly Detection Platform")
               - IMPORTANT: Concept names must be COMPLETE and should NOT end with prepositions (from, by, to, in, on, at, for, with, of) or incomplete verbs (learns, utilize, utilizes, learn, using)
               - Concept names should end with nouns like: System, Platform, Engine, Framework, Approach, Method, Algorithm, Network, Agent, Bridge, Simulator, Solution, Technique, Strategy, Detector, Classifier, Analyzer, Optimizer, Manager, Controller
               - A complete description (2-3 sentences explaining WHAT the concept is and HOW it works)
               - Novelty score (0-10)
               - Feasibility score (0-10)
               - At least 2 cited domains
            
            OUTPUT FORMAT (use this exact format for each concept):
            Concept 1: [Complete Name - must end with a noun like System, Platform, Engine, Framework, etc.]
            Description: [Complete 2-3 sentence description. Describe the concept itself, not the system that creates it.]
            Novelty: [number]/10
            Feasibility: [number]/10
            Domains: [domain1, domain2]
            
            IMPORTANT: 
            - Do NOT describe the system/method that creates concepts
            - Do NOT use asterisks
            - Do NOT use markdown formatting
            - Write clear, complete sentences about the CONCEPT itself
            - Do NOT include any instruction text or meta-commentary
            - Each description should be 2-3 complete sentences about the solution concept
            
            Repeat this format for all 5 concepts.
            
            If context from uploaded documents is provided, prioritize grounding your concepts in that context
            while still incorporating cross-domain insights."""),
            ("human", """Original Query: {query}{context}

Domain Knowledge:
{knowledge}

Analogical Mappings:
{analogies}

Generate exactly 5 hybrid solution concepts using the format specified above:""")
        ])
        
        chain = prompt | self.llm
        response = chain.invoke({
            "query": query,
            "context": context_section,
            "knowledge": knowledge_text,
            "analogies": analogy_text
        })
        
        if hasattr(response, 'content'):
            response = response.content
        elif hasattr(response, 'text'):
            response = response.text
        response = str(response)
        
        concepts = self._parse_concepts(response, domain_knowledge)
        
        return {
            "query": query,
            "concepts": concepts,
            "raw_response": response,
            "domain_citations": list(domain_knowledge.keys())
        }
    
    def _format_knowledge_for_synthesis(self, domain_knowledge: Dict[str, List[Dict]]) -> str:
        formatted = []
        for domain, chunks in domain_knowledge.items():
            formatted.append(f"\n=== {domain.upper()} ===")
            for i, chunk in enumerate(chunks[:1], 1):
                text = chunk.get('text', '')[:300]
                source = chunk.get('metadata', {}).get('source', 'Unknown')
                formatted.append(f"\n[Source: {source}]\n{text}\n")
        return "\n".join(formatted)
    
    def _format_analogies(self, analogies: Dict[str, any]) -> str:
        if not analogies.get("analogies_found", False):
            return "No analogies found. Proceed with general domain combination."
        formatted = ["\n=== ANALOGICAL MAPPINGS ===\n"]
        for i, analogy in enumerate(analogies.get("analogies", []), 1):
            formatted.append(f"Analogy {i}:")
            for key, value in analogy.items():
                formatted.append(f"  {key}: {value}")
            formatted.append("")
        return "\n".join(formatted)
    
    def _parse_concepts(self, response: str, domain_knowledge: Dict[str, List[Dict]]) -> List[Dict]:
        concepts = []
        response = re.sub(r'\*{2,}', '', response)
        response = re.sub(r'-{3,}', '', response)
        response = re.sub(r'={3,}', '', response)
        response = re.sub(r'^(Here|here) are.*?concepts?:', '', response, flags=re.IGNORECASE | re.DOTALL)
        response = re.sub(r'Requirements?:.*?Format:', '', response, flags=re.IGNORECASE | re.DOTALL)
        response = re.sub(r'CRITICAL FORMATTING RULES?:.*?OUTPUT FORMAT:', '', response, flags=re.IGNORECASE | re.DOTALL)
        
        concept_sections = re.split(r'\n\s*Concept\s+(\d+)\s*[:]', response, flags=re.IGNORECASE)
        
        if len(concept_sections) <= 1:
            concept_sections = re.split(r'\n\s*(?:Solution|Idea)\s+(\d+)\s*[:]', response, flags=re.IGNORECASE)
        
        if len(concept_sections) > 1:
            for i in range(1, len(concept_sections), 2):
                if i + 1 < len(concept_sections):
                    concept_num = concept_sections[i]
                    section = concept_sections[i + 1].strip()
                    if not section or len(section) < 20:
                        continue
                    concept = self._parse_single_concept(section, domain_knowledge)
                    if concept:
                        concepts.append(concept)
        else:
            concept_sections = re.split(r'\n\s*(?:Concept|Idea|Solution)\s*\d+\s*[:.]?\s*\n', response, flags=re.IGNORECASE)
            for section in concept_sections:
                section = section.strip()
                if not section or len(section) < 30:
                    continue
                if any(phrase in section.lower()[:100] for phrase in [
                    'here are', 'requirements', 'format', 'generate', 'distinct hybrid',
                    'combine insights', 'using identified analogies', 'output format',
                    'critical formatting', 'novelty feasibility analogy'
                ]):
                    continue
                concept = self._parse_single_concept(section, domain_knowledge)
                if concept:
                    concepts.append(concept)
        
        if len(concepts) > 5:
            concepts = concepts[:5]
        if len(concepts) < 5:
            alt_concepts = self._parse_alternative_format(response, domain_knowledge)
            for alt_concept in alt_concepts:
                if len(concepts) >= 5:
                    break
                is_duplicate = False
                for existing in concepts:
                    if existing.get("description", "")[:50] == alt_concept.get("description", "")[:50]:
                        is_duplicate = True
                        break
                if not is_duplicate:
                    concepts.append(alt_concept)
        return concepts[:5]
    
    def _parse_single_concept(self, section: str, domain_knowledge: Dict[str, List[Dict]]) -> Dict[str, any]:
        concept_name = None
        description = ""
        lines = section.split('\n')
        current_field = None
        for line in lines:
            line = line.strip()
            if not line:
                continue
            if re.match(r'^Description\s*[:]', line, re.IGNORECASE):
                current_field = 'description'
                desc_match = re.match(r'^Description\s*[:]\s*(.+)', line, re.IGNORECASE)
                if desc_match:
                    description = desc_match.group(1).strip()
                continue
            elif re.match(r'^Novelty\s*[:]', line, re.IGNORECASE):
                current_field = 'novelty'
                continue
            elif re.match(r'^Feasibility\s*[:]', line, re.IGNORECASE):
                current_field = 'feasibility'
                continue
            elif re.match(r'^Domains?\s*[:]', line, re.IGNORECASE):
                current_field = 'domains'
                continue
            if current_field == 'description':
                if description:
                    description += " " + line
                else:
                    description = line
            elif not concept_name and not current_field and re.match(r'^[A-Z][A-Za-z\s-]+$', line) and len(line) < 80:
                line_lower = line.lower()
                if not any(line_lower.endswith(f' {word}') or line_lower == word for word in 
                          ['from', 'by', 'to', 'in', 'on', 'at', 'for', 'with', 'of', 'learns', 'utilize', 'utilizes', 'learn', 'using']):
                    concept_name = line
        
        if not description:
            if concept_name:
                section = section.replace(concept_name, '', 1)
            section = re.sub(r'Novelty\s*[:\s]*\d+/?\d*\s*', '', section, flags=re.IGNORECASE)
            section = re.sub(r'Feasibility\s*[:\s]*\d+/?\d*\s*', '', section, flags=re.IGNORECASE)
            section = re.sub(r'Domains?\s*[:\s]*[A-Za-z,\s]+\s*', '', section, flags=re.IGNORECASE)
            section = re.sub(r'Concept\s*\d+\s*[:]', '', section, flags=re.IGNORECASE)
            section = re.sub(r'\|\|\|\|\|', ' ', section)
            section = re.sub(r'\s*\|\s*', ' ', section)
            description = re.sub(r'\n+', ' ', section)
            description = re.sub(r'\s+', ' ', description).strip()
        
        description = re.sub(r'\s+', ' ', description)
        description = description.strip()
        
        sentences = [s.strip() for s in description.split('.') if s.strip()]
        filtered_sentences = []
        for sentence in sentences:
            if len(sentence.split()) < 5:
                continue
            filtered_sentences.append(sentence)
        
        if filtered_sentences:
            description = '. '.join(filtered_sentences)
            if not description.endswith(('.', '!', '?')):
                description += '.'
        elif sentences:
            description = '. '.join(sentences[:2])
            if not description.endswith(('.', '!', '?')):
                description += '.'
        else:
            return None
        if len(description) < 30:
            return None
        
        novelty_score = self._extract_score(section, "novelty")
        feasibility_score = self._extract_score(section, "feasibility")
        
        raw_domains = []
        for domain in domain_knowledge.keys():
            if domain.lower() in section.lower():
                raw_domains.append(domain)
        if not raw_domains:
            raw_domains = list(domain_knowledge.keys())[:2] if domain_knowledge else []
        
        cited_domains = infer_domains_from_concept(
            description=description,
            name=concept_name,
            existing_domains=raw_domains
        )
        cited_domains = [clean_domain_name(d) for d in cited_domains]
        mappings = self._extract_mappings(section)
        
        if not concept_name:
            name_patterns = [
                r'\b([A-Z][A-Za-z\s-]+(?:Engine|System|Architecture|Framework|Approach|Method|Algorithm|Network|Agent|Bridge|Simulator|Solution|Technique|Strategy|Detector|Classifier|Analyzer|Optimizer|Manager|Controller))\b',
                r'\b([A-Z][A-Za-z\s-]{10,60}(?:engine|system|architecture|framework|approach|method|algorithm|network|agent|bridge|simulator|solution|technique|strategy|detector|classifier|analyzer))\b',
            ]
            for pattern in name_patterns:
                matches = re.finditer(pattern, description, re.IGNORECASE)
                for match in matches:
                    candidate = match.group(1).strip()
                    candidate = re.sub(r'\s+', ' ', candidate)
                    candidate = re.sub(r'\s+(from|by|to|in|on|at|for|with|of|learns|utilize|utilizes|learn|using|through|via|is|are|was|were|has|have|can|will)\s*$', '', candidate, flags=re.IGNORECASE)
                    if candidate and len(candidate) >= 10 and len(candidate) <= 70:
                        last_word = candidate.split()[-1].lower()
                        if last_word not in ['from', 'by', 'to', 'in', 'on', 'at', 'for', 'with', 'of', 'learns', 'utilize', 'utilizes', 'learn', 'using', 'through', 'via']:
                            concept_name = candidate
                            break
                if concept_name:
                    break
        
        relevance_score = round((novelty_score + feasibility_score) / 2, 1)
        
        return {
            "description": description[:500].strip(),
            "novelty_score": novelty_score,
            "feasibility_score": feasibility_score,
            "relevance_score": relevance_score,
            "cited_domains": cited_domains,
            "mappings": mappings,
            "name": concept_name
        }
    
    def _parse_alternative_format(self, response: str, domain_knowledge: Dict[str, List[Dict]]) -> List[Dict]:
        concepts = []
        sections = response.split('\n\n')
        for section in sections:
            section = section.strip()
            if len(section) < 30:
                continue
            if any(phrase in section.lower()[:100] for phrase in [
                'here are', 'requirements', 'format', 'generate', 'distinct hybrid',
                'combine insights', 'using identified analogies', 'output format',
                'critical formatting', 'novelty feasibility analogy'
            ]):
                continue
            concept = self._parse_single_concept(section, domain_knowledge)
            if concept:
                concepts.append(concept)
        return concepts
    
    def _extract_score(self, text: str, score_type: str) -> int:
        patterns = [
            rf"{score_type}\s*score[:\s]*(\d+)",
            rf"{score_type}[:\s]*(\d+)/10",
            rf"{score_type}[:\s]*(\d+)"
        ]
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                score = int(match.group(1))
                return max(0, min(10, score))
        return 5
    
    def _extract_mappings(self, text: str) -> List[str]:
        mappings = []
        pattern = r'([A-Za-z\s]+)\s*[↔<->]\s*([A-Za-z\s]+)'
        matches = re.findall(pattern, text)
        for match in matches:
            mappings.append(f"{match[0].strip()} ↔ {match[1].strip()}")
        return mappings
