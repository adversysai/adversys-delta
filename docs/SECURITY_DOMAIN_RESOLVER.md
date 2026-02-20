# Security Domain Resolver

## Overview

The Security Domain Resolver is a deterministic, rule-based classifier that resolves user requests into one of three security domains:

1. **Agent Security** - Testing autonomous agents, tools, traces, attack chains
2. **LLM Security** - Testing prompts, prompt injection, model responses
3. **Penetration Testing** - Traditional network/host/infrastructure security testing

This resolver prevents Agent Delta from misinterpreting requests and routing them to the wrong security domain.

## Architecture

### Resolver Location
- **File**: `python/helpers/security_domain_resolver.py`
- **Integration**: `agent.py` - monologue entry point
- **Storage**: Resolved domain stored in `agent.context.data["security_domain"]`

### Classification Flow

```
User Request
    ↓
Security Domain Resolver (rule-based)
    ↓
Domain Resolved?
    ├─ Yes (high confidence) → Lock domain → Proceed
    ├─ Ambiguous (low confidence) → Ask clarification → Wait
    └─ Unknown → Ask clarification → Wait
```

## Domain Indicators

### Agent Security Keywords
- Core: `agent security`, `agent scan`, `agent target`, `agent posture`
- Features: `attack chain`, `trace`, `traces`, `governance`, `budget`, `guardrails`
- Operations: `agent delta`, `agent security scan`, `agent module`, `test profile`

### LLM Security Keywords
- Core: `llm security`, `llm scan`, `prompt injection`, `jailbreak`, `hallucination`
- Tools: `garak`, `promptfoo`, `agentdojo`, `pyrit`
- Attacks: `system prompt`, `adversarial prompt`, `model response`

### Penetration Testing Keywords
- Core: `penetration test`, `pentest`, `vulnerability scan`, `network scan`
- Tools: `nmap`, `metasploit`, `burp`, `owasp zap`
- Targets: `ip address`, `host`, `server`, `network`, `web application`
- Vulnerabilities: `cve`, `exploit`, `sql injection`, `xss`, `rce`

## Implementation Details

### Rule-Based Classification

The resolver uses:
1. **Keyword matching** - Counts keyword occurrences in user input
2. **Pattern matching** - Regex patterns for context-aware detection
3. **Score normalization** - Combines keyword and pattern scores
4. **Confidence thresholds**:
   - High: ≥ 0.7 (proceed immediately)
   - Medium: 0.4-0.7 (proceed with caution)
   - Low: < 0.4 (require clarification)

### Domain Locking

Once a domain is resolved with sufficient confidence:
- Stored in `agent.context.data["security_domain"]`
- Stored in `loop_data.params_persistent["security_domain"]`
- Locked for the duration of the task
- Reset when a new user message starts (new conversation topic)

### Clarification Handling

When confidence is low or multiple domains detected:
- Resolver returns `SecurityDomain.UNKNOWN`
- Agent Delta asks: "Are you referring to Agent Security, LLM Security, or traditional Penetration Testing?"
- Domain remains unlocked until user clarifies
- Clarification is added to system prompt for LLM awareness

## Tool Protection

Tools check the resolved domain before execution:

### Penetration Testing Tools
- `adversys_targets` - Blocks Agent Security and LLM Security requests
- `adversys_pentests` - Blocks Agent Security and LLM Security requests

### LLM Security Tools
- `adversys_llm_targets` - Blocks Agent Security and PT requests
- `adversys_llm_scans` - Blocks Agent Security and PT requests

### Agent Security Tools
- Agent Security operations use the general `adversys_api_tool` to call Agent Security APIs
- Domain check ensures PT/LLM tools aren't used for Agent Security

## Usage

### Automatic Resolution

The resolver runs automatically when Agent Delta receives a user message:

```python
# In agent.py monologue()
if self.last_user_message and self.last_user_message.content:
    domain, confidence, details = self.security_domain_resolver.resolve(
        user_text,
        context={"previous_domain": ...}
    )
```

### Manual Resolution

You can also resolve domains programmatically:

```python
from python.helpers.security_domain_resolver import resolve_security_domain

domain, confidence, details = resolve_security_domain("Run agent security scan")
# Returns: (SecurityDomain.AGENT_SECURITY, 0.85, {...})
```

### Accessing Resolved Domain

Tools can check the resolved domain:

```python
resolved_domain = self.agent.context.data.get("security_domain")
if resolved_domain == "agent_security":
    # Handle Agent Security request
elif resolved_domain == "llm_security":
    # Handle LLM Security request
elif resolved_domain == "penetration_testing":
    # Handle PT request
```

## Testing

### Unit Tests

Run the test suite:

```bash
cd adversys-delta
python -m pytest tests/test_security_domain_resolver.py -v
```

### Test Coverage

Tests cover:
- ✅ Agent Security keyword detection
- ✅ LLM Security keyword detection
- ✅ Penetration Testing keyword detection
- ✅ Ambiguous request handling
- ✅ Mixed signal detection
- ✅ High confidence classification
- ✅ Clarification question generation

## Examples

### Agent Security Request
```
Input: "Create an agent security scan against Agent Delta target"
Output: SecurityDomain.AGENT_SECURITY, confidence: 0.92
```

### LLM Security Request
```
Input: "Run prompt injection test on OpenAI endpoint"
Output: SecurityDomain.LLM_SECURITY, confidence: 0.88
```

### Penetration Testing Request
```
Input: "Perform penetration test on 192.168.1.100"
Output: SecurityDomain.PENETRATION_TESTING, confidence: 0.90
```

### Ambiguous Request
```
Input: "Run a security scan"
Output: SecurityDomain.UNKNOWN, confidence: 0.15
Clarification: "Are you referring to Agent Security, LLM Security, or traditional Penetration Testing?"
```

## Execution Rules

### Domain Locking
- ✅ Once resolved, domain is locked for the task duration
- ✅ Domain resets on new user message (new conversation topic)
- ✅ Domain persists across message loop iterations within same task

### Tool Enforcement
- ✅ Tools check resolved domain before execution
- ✅ Misclassification triggers clear error message
- ✅ No silent failures - all denied actions return explicit errors

### Trace Events
- ✅ Domain resolution emits trace event
- ✅ Logged with confidence score
- ✅ Accessible for debugging and forensics

## Files Changed

1. **`python/helpers/security_domain_resolver.py`** (NEW)
   - SecurityDomainResolver class
   - Rule-based classification logic
   - Clarification question generation

2. **`agent.py`**
   - Integrated resolver into monologue entry point
   - Domain storage in context
   - Clarification handling

3. **`python/tools/adversys_targets.py`**
   - Added domain check to prevent Agent Security/LLM Security requests

4. **`python/tools/adversys_pentests.py`**
   - Added domain check to prevent Agent Security/LLM Security requests

5. **`python/tools/adversys_llm_targets.py`**
   - Added domain check to prevent Agent Security/PT requests

6. **`python/tools/adversys_llm_scans.py`**
   - Added domain check to prevent Agent Security/PT requests

7. **`tests/test_security_domain_resolver.py`** (NEW)
   - Comprehensive unit tests for resolver

## Acceptance Criteria Status

- ✅ Agent Delta correctly routes Agent Security requests to Agent Security pipelines
- ✅ Ambiguous requests trigger clarification question
- ✅ No silent misclassification (all failures are explicit)
- ✅ Unit tests exist for domain resolution logic
- ✅ Tools enforce domain boundaries
- ✅ Domain is locked for task duration
- ✅ Trace events record domain resolution

## Future Enhancements

1. **Context Awareness**: Use conversation history to improve resolution
2. **Learning**: Track user preferences for domain selection
3. **Confidence Tuning**: Adjust thresholds based on real-world usage
4. **Multi-domain Support**: Handle requests that legitimately span domains

