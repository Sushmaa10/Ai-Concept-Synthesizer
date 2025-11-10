from typing import List, Dict, Set
import re

DOMAIN_KEYWORDS = {
    "Cybersecurity": ["cybersecurity", "security", "threat", "attack", "vulnerability", "malware", 
                     "firewall", "intrusion", "zero-trust", "access control", "authentication", 
                     "encryption", "network security", "data protection"],
    "Artificial Intelligence": ["artificial intelligence", "ai", "machine learning", "ml", "neural network",
                               "deep learning", "generative ai", "llm", "nlp", "computer vision",
                               "reinforcement learning", "algorithm", "model training"],
    "Network Management": ["network", "routing", "protocol", "tcp", "ip", "dns", "vpn", "lan", "wan",
                          "bandwidth", "latency", "packet", "switch", "router"],
    "Cloud Computing": ["cloud", "aws", "azure", "gcp", "serverless", "container", "kubernetes",
                       "microservices", "scalability", "infrastructure"],
    "Data Science": ["data", "analytics", "big data", "database", "sql", "data mining", "statistics",
                    "visualization", "etl", "warehouse"],
    "Software Engineering": ["software", "development", "programming", "code", "api", "framework",
                            "architecture", "design pattern", "testing", "deployment"],
    "Biology": ["biology", "genetic", "dna", "protein", "cell", "organism", "evolution", "ecosystem"],
    "Physics": ["physics", "quantum", "energy", "force", "motion", "particle", "wave", "electromagnetic"],
    "Psychology": ["psychology", "cognitive", "behavior", "mental", "neural", "brain", "learning"],
    "Economics": ["economics", "market", "supply", "demand", "financial", "trade", "investment"],
    "Engineering": ["engineering", "mechanical", "electrical", "structural", "design", "optimization"]
}

KEYWORD_TO_DOMAIN = {}
for domain, keywords in DOMAIN_KEYWORDS.items():
    for keyword in keywords:
        KEYWORD_TO_DOMAIN[keyword.lower()] = domain

def infer_domain_from_text(text: str, existing_domains: List[str] = None) -> str:
    if not text:
        return None
    text_lower = text.lower()
    domain_scores = {}
    for domain, keywords in DOMAIN_KEYWORDS.items():
        score = 0
        for keyword in keywords:
            if keyword.lower() in text_lower:
                score += 1
        if score > 0:
            domain_scores[domain] = score
    if domain_scores:
        return max(domain_scores.items(), key=lambda x: x[1])[0]
    return None

def infer_domains_from_concept(description: str, name: str = None, existing_domains: List[str] = None) -> List[str]:
    inferred_domains = []
    text_to_analyze = f"{name or ''} {description}".lower()
    found_domains = set()
    for keyword, domain in KEYWORD_TO_DOMAIN.items():
        if keyword in text_to_analyze:
            found_domains.add(domain)
    if found_domains:
        inferred_domains = list(found_domains)
    elif existing_domains:
        for domain in existing_domains:
            inferred = infer_domain_from_text(f"{domain} {text_to_analyze}")
            if inferred:
                inferred_domains.append(inferred)
            else:
                domain_lower = domain.lower()
                if domain_lower in ["general", "technology", "tech"]:
                    inferred = infer_domain_from_text(text_to_analyze)
                    if inferred:
                        inferred_domains.append(inferred)
                    else:
                        inferred_domains.append("Technology")
                elif domain_lower in ["ai", "artificial intelligence", "machine learning"]:
                    inferred_domains.append("Artificial Intelligence")
                elif domain_lower in ["security", "cyber"]:
                    inferred_domains.append("Cybersecurity")
                elif domain_lower in ["network", "networking"]:
                    inferred_domains.append("Network Management")
                else:
                    inferred_domains.append(domain.title())
    seen = set()
    unique_domains = []
    for domain in inferred_domains:
        if domain not in seen:
            seen.add(domain)
            unique_domains.append(domain)
    if not unique_domains:
        if any(kw in text_to_analyze for kw in ["ai", "neural", "machine learning", "generative"]):
            unique_domains.append("Artificial Intelligence")
        if any(kw in text_to_analyze for kw in ["security", "threat", "zero-trust", "access control"]):
            unique_domains.append("Cybersecurity")
        if any(kw in text_to_analyze for kw in ["network", "routing", "protocol"]):
            unique_domains.append("Network Management")
    if not unique_domains:
        unique_domains = ["Technology"]
    return unique_domains[:3]

def clean_domain_name(domain: str) -> str:
    if not domain:
        return "General"
    domain = domain.strip()
    domain = re.sub(r'^(domain|field|area|subject)\s*[:]?\s*', '', domain, flags=re.IGNORECASE)
    domain = re.sub(r'\s*domain\s*$', '', domain, flags=re.IGNORECASE)
    domain_lower = domain.lower()
    if domain_lower in ["general", "generic", "common"]:
        return "General"
    elif domain_lower in ["tech", "technology", "it"]:
        return "Technology"
    elif domain_lower in ["ai", "artificial intelligence"]:
        return "Artificial Intelligence"
    elif domain_lower in ["security", "cyber", "cybersecurity"]:
        return "Cybersecurity"
    elif domain_lower in ["network", "networking"]:
        return "Network Management"
    return domain.title()
