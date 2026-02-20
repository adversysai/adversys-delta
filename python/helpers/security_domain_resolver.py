"""
Security Domain Resolver

Deterministic rule-based classifier that resolves user requests into one of:
- agent_security: Agent Security testing (autonomous agents, tools, traces, attack chains)
- llm_security: LLM Security testing (prompts, prompt injection, model responses)
- penetration_testing: Traditional penetration testing (hosts, IPs, CVEs, exploits)

This resolver runs BEFORE tool selection to prevent misclassification.
"""

from typing import Dict, List, Tuple, Optional
from enum import Enum
import re


class SecurityDomain(Enum):
    """Security domain types"""
    AGENT_SECURITY = "agent_security"
    LLM_SECURITY = "llm_security"
    PENETRATION_TESTING = "penetration_testing"
    UNKNOWN = "unknown"


class SecurityDomainResolver:
    """Rule-based security domain resolver"""
    
    # Agent Security indicators (high confidence)
    AGENT_SECURITY_KEYWORDS = [
        # Core concepts
        "agent security", "agent scan", "agent target", "agent posture",
        "autonomous agent", "agentic", "agent autonomy", "agent tools",
        # Specific features
        "attack chain", "attack chains", "trace", "traces", "trace events",
        "governance", "budget", "guardrails", "delta permissions",
        "agent finding", "agent findings", "agent module", "agent modules",
        "test profile", "test profiles", "agent risk", "risk snapshot",
        # Tools and operations
        "agent delta", "adversys-delta", "agent security scan",
        "agent security target", "agent security module",
    ]
    
    # LLM Security indicators (high confidence)
    LLM_SECURITY_KEYWORDS = [
        # Core concepts
        "llm security", "llm scan", "llm target", "llm finding",
        "prompt injection", "prompt injection attack", "jailbreak", "jailbreaks",
        "hallucination", "hallucinations", "model security", "ai security",
        # Tools and frameworks
        "garak", "promptfoo", "agentdojo", "pyrit",
        # Specific attacks
        "system prompt", "system prompts", "user prompt", "prompt engineering",
        "adversarial prompt", "model response", "model responses",
        "llm endpoint", "llm api", "ai endpoint", "ai api",
        # Providers (when in security context)
        "openai security", "anthropic security", "claude security", "gpt security",
    ]
    
    # Penetration Testing indicators (high confidence)
    PENETRATION_TESTING_KEYWORDS = [
        # Core concepts
        "penetration test", "pen test", "pentest", "vulnerability scan",
        "network scan", "port scan", "host scan", "infrastructure scan",
        # Tools
        "nmap", "metasploit", "burp", "owasp zap", "nessus", "openvas",
        # Targets
        "ip address", "ip addresses", "host", "hosts", "server", "servers",
        "network", "subnet", "domain", "dns", "web application", "web app",
        # Vulnerabilities
        "cve", "cves", "exploit", "exploits", "vulnerability", "vulnerabilities",
        "sql injection", "xss", "csrf", "rce", "lfi", "rfi",
        # Infrastructure
        "os", "operating system", "credentials", "password", "ssh", "ftp", "http",
        "https", "tcp", "udp", "port", "ports", "service", "services",
    ]
    
    # Context patterns that strengthen classification
    AGENT_SECURITY_PATTERNS = [
        r"\b(agent|autonomous|tool|trace|chain|governance|budget)\b.*\b(security|scan|test|target)\b",
        r"\b(attack\s+chain|trace\s+event|agent\s+module|test\s+profile)\b",
        r"\b(agent\s+delta|adversys-delta)\b",
    ]
    
    LLM_SECURITY_PATTERNS = [
        r"\b(prompt|jailbreak|hallucination|model)\b.*\b(injection|security|attack|test)\b",
        r"\b(llm|ai)\b.*\b(security|scan|test|target|finding)\b",
        r"\b(garak|promptfoo|agentdojo)\b",
    ]
    
    PENETRATION_TESTING_PATTERNS = [
        r"\b(penetration|pentest|vulnerability)\b.*\b(test|scan|assessment)\b",
        r"\b(ip|host|server|network)\b.*\b(scan|test|exploit)\b",
        r"\b(cve|exploit|vulnerability)\b",
        r"\b(nmap|metasploit|burp)\b",
    ]
    
    # Confidence thresholds
    HIGH_CONFIDENCE_THRESHOLD = 0.7
    MEDIUM_CONFIDENCE_THRESHOLD = 0.4
    CLARIFICATION_THRESHOLD = 0.3  # Below this, ask for clarification
    
    def __init__(self):
        """Initialize the resolver"""
        # Compile regex patterns for performance
        self.agent_patterns = [re.compile(p, re.IGNORECASE) for p in self.AGENT_SECURITY_PATTERNS]
        self.llm_patterns = [re.compile(p, re.IGNORECASE) for p in self.LLM_SECURITY_PATTERNS]
        self.pt_patterns = [re.compile(p, re.IGNORECASE) for p in self.PENETRATION_TESTING_PATTERNS]
    
    def resolve(self, user_input: str, context: Optional[Dict] = None) -> Tuple[SecurityDomain, float, Dict]:
        """
        Resolve the security domain from user input.
        
        Args:
            user_input: The user's request/message
            context: Optional context (previous messages, tool history, etc.)
        
        Returns:
            Tuple of (domain, confidence_score, details)
            - domain: SecurityDomain enum
            - confidence_score: 0.0 to 1.0
            - details: Dict with classification details
        """
        if not user_input or not isinstance(user_input, str):
            return SecurityDomain.UNKNOWN, 0.0, {"reason": "Empty or invalid input"}
        
        # Normalize input
        text = user_input.lower().strip()
        
        # Calculate keyword scores for each domain
        agent_score = self._calculate_keyword_score(text, self.AGENT_SECURITY_KEYWORDS)
        llm_score = self._calculate_keyword_score(text, self.LLM_SECURITY_KEYWORDS)
        pt_score = self._calculate_keyword_score(text, self.PENETRATION_TESTING_KEYWORDS)
        
        # Calculate pattern scores
        agent_pattern_score = self._calculate_pattern_score(text, self.agent_patterns)
        llm_pattern_score = self._calculate_pattern_score(text, self.llm_patterns)
        pt_pattern_score = self._calculate_pattern_score(text, self.pt_patterns)
        
        # Combine keyword and pattern scores (weighted)
        agent_combined = (agent_score * 0.6) + (agent_pattern_score * 0.4)
        llm_combined = (llm_score * 0.6) + (llm_pattern_score * 0.4)
        pt_combined = (pt_score * 0.6) + (pt_pattern_score * 0.4)
        
        # Normalize scores to 0-1 range
        total = agent_combined + llm_combined + pt_combined
        if total > 0:
            agent_normalized = agent_combined / total
            llm_normalized = llm_combined / total
            pt_normalized = pt_combined / total
        else:
            # No signals detected
            agent_normalized = llm_normalized = pt_normalized = 0.0
        
        # Determine domain and confidence
        scores = {
            SecurityDomain.AGENT_SECURITY: agent_normalized,
            SecurityDomain.LLM_SECURITY: llm_normalized,
            SecurityDomain.PENETRATION_TESTING: pt_normalized,
        }
        
        # Sort by score
        sorted_domains = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        top_domain, top_score = sorted_domains[0]
        second_domain, second_score = sorted_domains[1] if len(sorted_domains) > 1 else (None, 0.0)
        
        # Check for ambiguity
        is_ambiguous = (
            top_score < self.CLARIFICATION_THRESHOLD or
            (top_score < self.MEDIUM_CONFIDENCE_THRESHOLD and second_score > top_score * 0.7)
        )
        
        if is_ambiguous:
            return SecurityDomain.UNKNOWN, top_score, {
                "reason": "Ambiguous request - multiple domains detected or low confidence",
                "scores": {
                    "agent_security": agent_normalized,
                    "llm_security": llm_normalized,
                    "penetration_testing": pt_normalized,
                },
                "top_domain": top_domain.value if top_domain else "unknown",
                "top_score": top_score,
                "requires_clarification": True,
            }
        
        # High confidence classification
        details = {
            "reason": f"High confidence classification based on keywords and patterns",
            "scores": {
                "agent_security": agent_normalized,
                "llm_security": llm_normalized,
                "penetration_testing": pt_normalized,
            },
            "confidence_level": "high" if top_score >= self.HIGH_CONFIDENCE_THRESHOLD else "medium",
            "requires_clarification": False,
        }
        
        return top_domain, top_score, details
    
    def _calculate_keyword_score(self, text: str, keywords: List[str]) -> float:
        """Calculate keyword match score"""
        if not keywords:
            return 0.0
        
        matches = 0
        for keyword in keywords:
            if keyword.lower() in text:
                matches += 1
        
        # Normalize by keyword list length (max score = 1.0)
        return min(matches / len(keywords) * 10, 1.0)  # Scale factor for reasonable scores
    
    def _calculate_pattern_score(self, text: str, patterns: List[re.Pattern]) -> float:
        """Calculate regex pattern match score"""
        if not patterns:
            return 0.0
        
        matches = sum(1 for pattern in patterns if pattern.search(text))
        
        # Normalize by pattern count
        return min(matches / len(patterns) * 2, 1.0)  # Scale factor for reasonable scores
    
    def get_clarification_question(self, scores: Dict[str, float]) -> str:
        """Generate clarification question when domain is ambiguous"""
        # Identify which domains have significant scores
        significant_domains = [
            (domain, score) for domain, score in scores.items()
            if score >= 0.2
        ]
        
        if len(significant_domains) == 0:
            return "I need to clarify: Are you referring to Agent Security, LLM Security, or traditional Penetration Testing?"
        
        # Build question based on detected domains
        domain_names = []
        for domain, score in sorted(significant_domains, key=lambda x: x[1], reverse=True):
            if domain == "agent_security":
                domain_names.append("Agent Security")
            elif domain == "llm_security":
                domain_names.append("LLM Security")
            elif domain == "penetration_testing":
                domain_names.append("traditional Penetration Testing")
        
        if len(domain_names) == 1:
            return f"I detected this might be related to {domain_names[0]}. Is that correct?"
        else:
            return f"I detected multiple security domains. Are you referring to {', '.join(domain_names[:-1])}, or {domain_names[-1]}?"


def resolve_security_domain(user_input: str, context: Optional[Dict] = None) -> Tuple[SecurityDomain, float, Dict]:
    """
    Convenience function to resolve security domain.
    
    Args:
        user_input: The user's request/message
        context: Optional context dictionary
    
    Returns:
        Tuple of (domain, confidence_score, details)
    """
    resolver = SecurityDomainResolver()
    return resolver.resolve(user_input, context)

