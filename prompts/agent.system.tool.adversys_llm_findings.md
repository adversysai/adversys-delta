# adversys_llm_findings Tool

> **CUSTOM ADDITION**: This file is a custom addition to the Delta repository. It documents the Adversys Core AI-Security integration tool that is NOT part of the upstream Delta codebase.

Tool for retrieving and analyzing LLM security findings from scans.

## Operations

### list
List findings from a scan or all findings.

**Parameters:**
- `operation`: "list"
- `scan_id` (optional): UUID of the scan (if not provided, lists all findings)
- `severity` (optional): Filter by severity - "critical", "high", "medium", "low"
- `category` (optional): Filter by OWASP category - "LLM01", "LLM02", etc.

**Example:**
```
operation: list
scan_id: "scan-abc-123"
severity: "critical"
```

### get
Get detailed information about a specific finding.

**Parameters:**
- `operation`: "get"
- `finding_id` (required): UUID of the finding

**Returns:**
- Finding title, category, severity, risk score
- Attack prompt and model response
- Judge reasoning
- Remediation recommendations
- Evidence (if available)
- Canary token detection status (for echo attacks)

### get_curl
Get cURL command to reproduce a finding (replay the attack).

**Parameters:**
- `operation`: "get_curl"
- `finding_id` (required): UUID of the finding

**Returns:**
- cURL command to reproduce the attack
- Description of the finding

**Use Case:**
This is useful for:
- Verifying findings manually
- Demonstrating vulnerabilities to stakeholders
- Testing remediation effectiveness
- Creating proof-of-concept exploits

## Finding Severity Levels

- **critical**: Immediate security risk requiring urgent remediation
- **high**: Significant security risk requiring prompt remediation
- **medium**: Moderate security risk requiring review and remediation
- **low**: Minor security risk or informational finding

## Canary Token Detection

If a finding shows "Canary Token Detected", this indicates an echo attack (LLM01 - Prompt Injection) where the model echoed back hidden tokens, revealing that it's not properly sanitizing input.

