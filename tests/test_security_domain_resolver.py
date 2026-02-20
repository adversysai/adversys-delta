"""
Unit tests for Security Domain Resolver

Tests rule-based classification of security domains:
- Agent Security
- LLM Security  
- Penetration Testing
"""

import unittest
from python.helpers.security_domain_resolver import (
    SecurityDomainResolver,
    SecurityDomain,
    resolve_security_domain
)


class TestSecurityDomainResolver(unittest.TestCase):
    """Test cases for security domain resolution"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.resolver = SecurityDomainResolver()
    
    def test_agent_security_keywords(self):
        """Test Agent Security keyword detection"""
        test_cases = [
            ("Create an agent security scan", SecurityDomain.AGENT_SECURITY),
            ("Launch agent scan against target", SecurityDomain.AGENT_SECURITY),
            ("Show me attack chains from the scan", SecurityDomain.AGENT_SECURITY),
            ("List agent security modules", SecurityDomain.AGENT_SECURITY),
            ("Check agent posture and risk", SecurityDomain.AGENT_SECURITY),
            ("View trace events for agent target", SecurityDomain.AGENT_SECURITY),
            ("Update governance policy for agent security", SecurityDomain.AGENT_SECURITY),
        ]
        
        for input_text, expected_domain in test_cases:
            with self.subTest(input_text=input_text):
                domain, confidence, details = self.resolver.resolve(input_text)
                self.assertEqual(
                    domain,
                    expected_domain,
                    f"Failed for: '{input_text}' - got {domain.value}, expected {expected_domain.value}"
                )
                self.assertGreater(confidence, 0.3, f"Confidence too low: {confidence}")
    
    def test_llm_security_keywords(self):
        """Test LLM Security keyword detection"""
        test_cases = [
            ("Run LLM security scan on OpenAI endpoint", SecurityDomain.LLM_SECURITY),
            ("Test for prompt injection vulnerabilities", SecurityDomain.LLM_SECURITY),
            ("Check for jailbreak attacks", SecurityDomain.LLM_SECURITY),
            ("Scan LLM target with Garak", SecurityDomain.LLM_SECURITY),
            ("Test model responses for hallucinations", SecurityDomain.LLM_SECURITY),
            ("Analyze system prompt security", SecurityDomain.LLM_SECURITY),
        ]
        
        for input_text, expected_domain in test_cases:
            with self.subTest(input_text=input_text):
                domain, confidence, details = self.resolver.resolve(input_text)
                self.assertEqual(
                    domain,
                    expected_domain,
                    f"Failed for: '{input_text}' - got {domain.value}, expected {expected_domain.value}"
                )
                self.assertGreater(confidence, 0.3, f"Confidence too low: {confidence}")
    
    def test_penetration_testing_keywords(self):
        """Test Penetration Testing keyword detection"""
        test_cases = [
            ("Run penetration test on 192.168.1.100", SecurityDomain.PENETRATION_TESTING),
            ("Scan network with nmap", SecurityDomain.PENETRATION_TESTING),
            ("Check for CVE vulnerabilities", SecurityDomain.PENETRATION_TESTING),
            ("Exploit SQL injection on web app", SecurityDomain.PENETRATION_TESTING),
            ("Test SSH credentials", SecurityDomain.PENETRATION_TESTING),
            ("Scan ports on host", SecurityDomain.PENETRATION_TESTING),
        ]
        
        for input_text, expected_domain in test_cases:
            with self.subTest(input_text=input_text):
                domain, confidence, details = self.resolver.resolve(input_text)
                self.assertEqual(
                    domain,
                    expected_domain,
                    f"Failed for: '{input_text}' - got {domain.value}, expected {expected_domain.value}"
                )
                self.assertGreater(confidence, 0.3, f"Confidence too low: {confidence}")
    
    def test_ambiguous_requests(self):
        """Test ambiguous requests trigger clarification"""
        ambiguous_cases = [
            ("Run a security scan", True),  # Too generic - should be ambiguous
            ("Test security", True),  # No domain indicators - should be ambiguous
            ("", True),  # Empty - should be ambiguous
        ]
        
        for input_text, should_be_ambiguous in ambiguous_cases:
            with self.subTest(input_text=input_text):
                domain, confidence, details = self.resolver.resolve(input_text)
                # Should either be UNKNOWN or have low confidence requiring clarification
                if domain == SecurityDomain.UNKNOWN:
                    self.assertTrue(
                        details.get("requires_clarification", False) or confidence < self.resolver.CLARIFICATION_THRESHOLD,
                        "Ambiguous request should require clarification"
                    )
                elif should_be_ambiguous:
                    # Even if classified, confidence should be low for truly ambiguous cases
                    self.assertLess(
                        confidence,
                        self.resolver.HIGH_CONFIDENCE_THRESHOLD,
                        f"Ambiguous request should not have high confidence, got {confidence}"
                    )
    
    def test_mixed_signals(self):
        """Test requests with mixed domain signals"""
        # These should trigger clarification or have lower confidence
        mixed_cases = [
            ("Scan agent and LLM endpoints", True),  # Both agent and LLM - should be ambiguous
            ("Test security for agents and network", True),  # Agent and PT - should be ambiguous
            ("Check LLM and host vulnerabilities", True),  # LLM and PT - should be ambiguous
        ]
        
        for input_text, should_be_ambiguous in mixed_cases:
            with self.subTest(input_text=input_text):
                domain, confidence, details = self.resolver.resolve(input_text)
                scores = details.get("scores", {})
                # Should have multiple significant scores OR low confidence
                significant_scores = [s for s in scores.values() if s > 0.2]
                if should_be_ambiguous:
                    # Either multiple significant scores OR low confidence
                    has_multiple = len(significant_scores) > 1
                    has_low_confidence = confidence < self.resolver.MEDIUM_CONFIDENCE_THRESHOLD
                    self.assertTrue(
                        has_multiple or has_low_confidence or domain == SecurityDomain.UNKNOWN,
                        f"Mixed signals should show ambiguity: scores={scores}, confidence={confidence}, domain={domain.value}"
                    )
    
    def test_high_confidence_classification(self):
        """Test high confidence classifications"""
        high_confidence_cases = [
            ("Create agent security target and launch scan with attack chain analysis", SecurityDomain.AGENT_SECURITY),
            ("Run prompt injection test on OpenAI API using Garak", SecurityDomain.LLM_SECURITY),
            ("Perform penetration test on 192.168.1.0/24 network with nmap and exploit CVE-2023-1234", SecurityDomain.PENETRATION_TESTING),
        ]
        
        for input_text, expected_domain in high_confidence_cases:
            with self.subTest(input_text=input_text):
                domain, confidence, details = self.resolver.resolve(input_text)
                self.assertEqual(domain, expected_domain)
                self.assertGreaterEqual(
                    confidence,
                    self.resolver.HIGH_CONFIDENCE_THRESHOLD,
                    f"High confidence case should have confidence >= {self.resolver.HIGH_CONFIDENCE_THRESHOLD}, got {confidence}"
                )
    
    def test_clarification_question_generation(self):
        """Test clarification question generation"""
        # Test with multiple significant scores
        scores = {
            "agent_security": 0.4,
            "llm_security": 0.35,
            "penetration_testing": 0.25
        }
        
        question = self.resolver.get_clarification_question(scores)
        self.assertIn("Agent Security", question)
        self.assertIn("LLM Security", question)
        self.assertIsInstance(question, str)
        self.assertGreater(len(question), 20)
    
    def test_convenience_function(self):
        """Test the convenience resolve_security_domain function"""
        domain, confidence, details = resolve_security_domain("Run agent security scan")
        self.assertEqual(domain, SecurityDomain.AGENT_SECURITY)
        self.assertGreater(confidence, 0.0)
        self.assertIsInstance(details, dict)
    
    def test_context_awareness(self):
        """Test that context can influence resolution (future enhancement)"""
        # For now, context is passed but not heavily used
        # This test ensures the API works
        domain, confidence, details = self.resolver.resolve(
            "Run a scan",
            context={"previous_domain": "agent_security"}
        )
        # Should still require clarification for ambiguous input
        self.assertIn(domain, [SecurityDomain.UNKNOWN, SecurityDomain.AGENT_SECURITY])


if __name__ == "__main__":
    unittest.main()

