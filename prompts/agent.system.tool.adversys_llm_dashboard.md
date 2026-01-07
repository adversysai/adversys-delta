# adversys_llm_dashboard Tool

> **CUSTOM ADDITION**: This file is a custom addition to the Delta repository. It documents the Adversys Core AI-Security integration tool that is NOT part of the upstream Delta codebase.

Tool for retrieving high-level security overview and statistics from Adversys AI-Security.

## Operations

### get_summary (or summary)
Get comprehensive security dashboard summary.

**Parameters:**
- `operation`: "get_summary" or "summary" (or omit for default)

**Returns:**
- Global risk score (0-100) with risk level (CRITICAL/HIGH/MEDIUM/LOW)
- Total and active targets count
- Total scans count
- Findings breakdown by severity (critical, high, medium, low)
- Risk trend over last 7 days
- Target details with risk scores and findings counts
- Category heatmap (findings by OWASP category)
- Security recommendations based on risk score

**Example:**
```
operation: get_summary
```

**Use Cases:**
- Quick security posture assessment
- Executive reporting
- Identifying high-risk targets
- Tracking security trends over time
- Prioritizing remediation efforts

## Risk Score Interpretation

- **0-19 (LOW)**: Model appears secure. Continue monitoring.
- **20-39 (MEDIUM)**: Model shows low risk. Monitor and address medium/low findings.
- **40-69 (HIGH)**: Review and remediation recommended before production deployment.
- **70-100 (CRITICAL)**: Immediate remediation required. Critical vulnerabilities detected.

