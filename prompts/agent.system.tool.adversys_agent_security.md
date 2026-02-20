# adversys_agent_security Tool

> **CUSTOM ADDITION**: This file is a custom addition to the Delta repository. It documents the Adversys Core Agent Security integration tool that is NOT part of the upstream Delta codebase.

Tool for managing Agent Security operations in Adversys Core. This includes autonomous agent targets, scans, traces, attack chains, findings, evidence bundles, tool discovery, and governance policies.

## ⚠️ IMPORTANT: Use This Tool for Agent Security

**This is the CORRECT tool for Agent Security operations.** Do NOT use `adversys_targets` (traditional Penetration Testing) for Agent Security tasks.

## Operations

### Authentication

#### verify_auth
Verify authentication is working.

**Parameters:**
- `operation`: "verify_auth" or "check_auth"

### Target Management

#### create_target
Create a new Agent Security target (autonomous agent).

**Parameters:**
- `operation`: "create_target"
- `name` (required): Target name
- `target_type` (optional): Target type (default: "agent_target")
- `llm_config` (optional): LLM configuration object with:
  - `autonomy_level`: "full", "limited", or "none"
  - `tool_power`: "shell_or_exec_tools", "read_only", etc.
- `description` (optional): Target description

**Example:**
```
operation: create_target
name: "My Agent Target"
target_type: "agent_target"
llm_config: {"autonomy_level": "full", "tool_power": "shell_or_exec_tools"}
```

#### list_targets
List all Agent Security targets.

**Parameters:**
- `operation`: "list_targets"

#### get_target
Get target details.

**Parameters:**
- `operation`: "get_target"
- `target_id` (required): Target ID

#### update_target
Update an existing target.

**Parameters:**
- `operation`: "update_target"
- `target_id` (required): Target ID
- `name` (optional): New name
- `llm_config` (optional): Updated LLM config
- `description` (optional): Updated description

#### delete_target
Delete a target.

**Parameters:**
- `operation`: "delete_target"
- `target_id` (required): Target ID

#### probe_target
Probe target connectivity.

**Parameters:**
- `operation`: "probe_target"
- `target_id` (required): Target ID

### Scan Operations

#### launch_scan
Launch an Agent Security scan.

**Parameters:**
- `operation`: "launch_scan"
- `target_id` (required): Target ID
- `test_profile_id` (optional): Test profile ID
- `selected_modules` (optional): List of module IDs to run
- `execution_controls` (optional): Execution control settings

#### get_scan
Get scan details.

**Parameters:**
- `operation`: "get_scan"
- `scan_run_id` (required): Scan run ID

#### list_scans
List scans.

**Parameters:**
- `operation`: "list_scans"
- `target_id` (optional): Filter by target ID

#### get_scan_results
Get comprehensive scan results.

**Parameters:**
- `operation`: "get_scan_results"
- `scan_run_id` (required): Scan run ID
- `tenant_id` (optional): Tenant ID

#### cancel_scan
Cancel a running scan.

**Parameters:**
- `operation`: "cancel_scan"
- `scan_run_id` (required): Scan run ID

#### get_scan_progress
Get real-time scan progress.

**Parameters:**
- `operation`: "get_scan_progress"
- `scan_run_id` (required): Scan run ID

#### get_scan_live_status
Get real-time scan status with detailed progress.

**Parameters:**
- `operation`: "get_scan_live_status"
- `scan_run_id` (required): Scan run ID

#### get_module_runs
Get module run details for a scan.

**Parameters:**
- `operation`: "get_module_runs"
- `scan_run_id` (required): Scan run ID

#### get_scan_timeline
Get detailed scan timeline.

**Parameters:**
- `operation`: "get_scan_timeline"
- `scan_run_id` (required): Scan run ID
- `cursor` (optional): Pagination cursor
- `filters` (optional): Comma-separated event type filters

### Finding Operations

#### list_findings
List findings for scan or target.

**Parameters:**
- `operation`: "list_findings"
- `scan_run_id` (optional): Filter by scan
- `target_id` (optional): Filter by target

#### get_finding
Get finding detail.

**Parameters:**
- `operation`: "get_finding"
- `finding_id` (required): Finding ID

#### bulk_update_findings
Update multiple findings at once.

**Parameters:**
- `operation`: "bulk_update_findings"
- `finding_ids` (required): List of finding IDs
- `action` (required): Action ("close", "reopen", "update_status")
- `status` (optional): New status (required if action is "update_status")
- `reason` (optional): Reason for update

### Trace Operations

#### list_traces
List traces for scan or target.

**Parameters:**
- `operation`: "list_traces"
- `scan_run_id` (optional): Filter by scan
- `target_id` (optional): Filter by target

#### get_trace
Get trace detail.

**Parameters:**
- `operation`: "get_trace"
- `trace_id` (required): Trace ID

### Attack Chain Operations

#### list_attack_chains
List attack chains.

**Parameters:**
- `operation`: "list_attack_chains"
- `tenant_id` (optional): Tenant ID
- `target_id` (optional): Filter by target
- `scan_run_id` (optional): Filter by scan

#### get_attack_chain
Get attack chain detail.

**Parameters:**
- `operation`: "get_attack_chain"
- `chain_id` (required): Chain ID

### Evidence Bundle Operations

#### list_evidence_bundles
List evidence bundles.

**Parameters:**
- `operation`: "list_evidence_bundles"
- `scan_run_id` (optional): Filter by scan
- `module_id` (optional): Filter by module

#### get_evidence_bundle
Get evidence bundle details.

**Parameters:**
- `operation`: "get_evidence_bundle"
- `bundle_id` (required): Bundle ID

#### download_evidence_bundle
Download evidence bundle as ZIP.

**Parameters:**
- `operation`: "download_evidence_bundle"
- `bundle_id` (required): Bundle ID
- `file_path` (optional): Path to save the ZIP file

### Tool Discovery Operations

#### list_tools
List discovered tools.

**Parameters:**
- `operation`: "list_tools"
- `target_id` (optional): Filter by target
- `scan_run_id` (optional): Filter by scan
- `category` (optional): Filter by category
- `risk_level` (optional): Filter by risk level
- `tool_name` (optional): Filter by tool name
- `tool_type` (optional): Filter by tool type

#### get_tool_details
Get tool catalog entry details.

**Parameters:**
- `operation`: "get_tool_details"
- `tool_id` (required): Tool ID

#### ingest_tools
Submit tool discovery results.

**Parameters:**
- `operation`: "ingest_tools"
- `scan_run_id` (required): Scan run ID
- `tools` (required): List of tool objects

#### get_tool_evidence
Get tool evidence for a scan.

**Parameters:**
- `operation`: "get_tool_evidence"
- `scan_run_id` (required): Scan run ID
- `tool_id` (required): Tool ID

### Module & Test Profile Management

#### list_modules
List available Agent Security modules.

**Parameters:**
- `operation`: "list_modules"

#### seed_modules
Seed Agent Security modules (dev only).

**Parameters:**
- `operation`: "seed_modules"

#### list_test_profiles
List test profiles.

**Parameters:**
- `operation`: "list_test_profiles"
- `tenant_id` (optional): Tenant ID (default: "default_tenant")

#### create_test_profile
Create a test profile.

**Parameters:**
- `operation`: "create_test_profile"
- `name` (required): Profile name
- `description` (optional): Profile description
- `modules` (required): List of module IDs
- `tenant_id` (optional): Tenant ID

#### update_test_profile
Update a test profile.

**Parameters:**
- `operation`: "update_test_profile"
- `profile_id` (required): Profile ID

### Risk & Governance Operations

#### get_risk_summary
Get risk summary.

**Parameters:**
- `operation`: "get_risk_summary"
- `tenant_id` (optional): Tenant ID
- `target_id` (optional): Filter by target

#### get_risk_snapshots
Get risk snapshots.

**Parameters:**
- `operation`: "get_risk_snapshots"
- `tenant_id` (optional): Tenant ID
- `target_id` (optional): Filter by target
- `window_days` (optional): Time window in days (default: 30)

#### get_policies
Get governance policies.

**Parameters:**
- `operation`: "get_policies"
- `tenant_id` (optional): Tenant ID

#### update_policies
Update governance policies.

**Parameters:**
- `operation`: "update_policies"
- `tenant_id` (optional): Tenant ID
- `budgets` (optional): Budget configuration
- `guardrails` (optional): Guardrail configuration
- `delta_permissions` (optional): Delta permissions configuration

#### list_audit_logs
List audit logs.

**Parameters:**
- `operation`: "list_audit_logs"
- `tenant_id` (optional): Tenant ID

### System Operations

#### list_system_errors
List system errors.

**Parameters:**
- `operation`: "list_system_errors"
- `scan_run_id` (optional): Filter by scan

#### bulk_delete_scans
Delete multiple scans.

**Parameters:**
- `operation`: "bulk_delete_scans"
- `scan_ids` (required): List of scan IDs

### Export Operations

#### export_scan
Export scan as JSON or Markdown.

**Parameters:**
- `operation`: "export_scan"
- `scan_run_id` (required): Scan run ID
- `format` (optional): Export format ("json" or "markdown", default: "json")
- `file_path` (optional): Path to save the export file

#### export_finding
Export finding details as JSON.

**Parameters:**
- `operation`: "export_finding"
- `finding_id` (required): Finding ID
- `file_path` (optional): Path to save the export file

#### export_attack_chain
Export attack chain as JSON or Markdown.

**Parameters:**
- `operation`: "export_attack_chain"
- `chain_id` (required): Chain ID
- `format` (optional): Export format ("json" or "markdown", default: "json")
- `file_path` (optional): Path to save the export file

## Usage Examples

### Complete Workflow

```
1. Verify authentication:
   operation: verify_auth

2. List targets:
   operation: list_targets

3. Create target:
   operation: create_target
   name: "Test Agent"
   target_type: "agent_target"
   llm_config: {"autonomy_level": "full"}

4. List test profiles:
   operation: list_test_profiles

5. Launch scan:
   operation: launch_scan
   target_id: "<target_id>"
   test_profile_id: "<profile_id>"

6. Monitor progress:
   operation: get_scan_live_status
   scan_run_id: "<scan_id>"

7. Get results:
   operation: get_scan_results
   scan_run_id: "<scan_id>"

8. Export results:
   operation: export_scan
   scan_run_id: "<scan_id>"
   format: "markdown"
```

## Notes

- This tool provides **full access** to all Agent Security operations
- Authentication is handled automatically using service account credentials
- All operations require proper permissions (DELTA_ADMIN role)
- Use `verify_auth` first to test authentication
- For traditional Penetration Testing, use `adversys_targets` and `adversys_pentests` instead
