"""
CUSTOM ADDITION: Adversys Agent Security Tool
==============================================
This file is a custom addition to Delta for Adversys Core Agent Security integration.
It provides tools for managing and executing Agent Security operations (autonomous agents, traces, attack chains).

This is NOT part of the upstream Delta codebase.
"""
import json
import time
from typing import Optional, List, Dict, Any
from python.helpers.tool import Tool, Response
from python.helpers.print_style import PrintStyle
from python.tools.adversys_api_tool import AdversysAPI


class AdversysAgentSecurity(AdversysAPI):
    """Tool for managing Agent Security operations in Adversys Core"""
    
    async def _verify_authentication(self) -> Response:
        """Verify authentication is working by testing a simple endpoint"""
        try:
            resp = self.api_client.get("/api/v1/agent-security/health")
            if resp.status_code == 200:
                return Response(
                    message="✅ Authentication verified successfully",
                    break_loop=False
                )
            elif resp.status_code == 401:
                return Response(
                    message="❌ Authentication failed (401). Please check:\n"
                           "1. ADVERSYS_API_USERNAME or AGENT_DELTA_USERNAME is set\n"
                           "2. ADVERSYS_API_PASSWORD or AGENT_DELTA_PASSWORD is set\n"
                           "3. The username matches 'agent-delta' or ends with '-delta'\n"
                           "4. The service account has DELTA_ADMIN role in governance policy",
                    break_loop=False
                )
            else:
                return Response(
                    message=f"⚠️ Authentication check returned status {resp.status_code}",
                    break_loop=False
                )
        except Exception as e:
            return Response(
                message=f"❌ Authentication verification failed: {str(e)}\n"
                       "Please check your ADVERSYS_API_URL, ADVERSYS_API_USERNAME, and ADVERSYS_API_PASSWORD environment variables.",
                break_loop=False
            )
    
    async def execute(self, **kwargs) -> Response:
        """Execute Agent Security operation"""
        operation = self.args.get("operation", "").lower()
        
        if operation == "create_target":
            return await self._create_target()
        elif operation == "list_targets":
            return await self._list_targets()
        elif operation == "get_target":
            return await self._get_target()
        elif operation == "update_target":
            return await self._update_target()
        elif operation == "delete_target":
            return await self._delete_target()
        elif operation == "probe_target":
            return await self._probe_target()
        elif operation == "list_modules":
            return await self._list_modules()
        elif operation == "seed_modules":
            return await self._seed_modules()
        elif operation == "list_test_profiles":
            return await self._list_test_profiles()
        elif operation == "create_test_profile":
            return await self._create_test_profile()
        elif operation == "update_test_profile":
            return await self._update_test_profile()
        elif operation == "launch_scan":
            return await self._launch_scan()
        elif operation == "get_scan":
            return await self._get_scan()
        elif operation == "list_scans":
            return await self._list_scans()
        elif operation == "get_scan_results":
            return await self._get_scan_results()
        elif operation == "list_traces":
            return await self._list_traces()
        elif operation == "get_trace":
            return await self._get_trace()
        elif operation == "list_findings":
            return await self._list_findings()
        elif operation == "get_finding":
            return await self._get_finding()
        elif operation == "list_attack_chains":
            return await self._list_attack_chains()
        elif operation == "get_attack_chain":
            return await self._get_attack_chain()
        elif operation == "get_risk_summary":
            return await self._get_risk_summary()
        elif operation == "get_risk_snapshots":
            return await self._get_risk_snapshots()
        elif operation == "list_system_errors":
            return await self._list_system_errors()
        elif operation == "get_policies":
            return await self._get_policies()
        elif operation == "update_policies":
            return await self._update_policies()
        elif operation == "list_audit_logs":
            return await self._list_audit_logs()
        elif operation == "list_evidence_bundles":
            return await self._list_evidence_bundles()
        elif operation == "get_evidence_bundle":
            return await self._get_evidence_bundle()
        elif operation == "download_evidence_bundle":
            return await self._download_evidence_bundle()
        elif operation == "list_tools":
            return await self._list_tools()
        elif operation == "get_tool_details":
            return await self._get_tool_details()
        elif operation == "ingest_tools":
            return await self._ingest_tools()
        elif operation == "get_tool_evidence":
            return await self._get_tool_evidence()
        elif operation == "cancel_scan":
            return await self._cancel_scan()
        elif operation == "get_scan_progress":
            return await self._get_scan_progress()
        elif operation == "get_module_runs":
            return await self._get_module_runs()
        elif operation == "get_scan_live_status":
            return await self._get_scan_live_status()
        elif operation == "export_scan":
            return await self._export_scan()
        elif operation == "export_finding":
            return await self._export_finding()
        elif operation == "export_attack_chain":
            return await self._export_attack_chain()
        elif operation == "get_scan_timeline":
            return await self._get_scan_timeline()
        elif operation == "bulk_delete_scans":
            return await self._bulk_delete_scans()
        elif operation == "bulk_update_findings":
            return await self._bulk_update_findings()
        elif operation == "verify_auth" or operation == "check_auth":
            return await self._verify_authentication()
        else:
            return Response(
                message=f"Unknown operation: {operation}. Valid operations: create_target, list_targets, get_target, update_target, delete_target, probe_target, list_modules, seed_modules, list_test_profiles, create_test_profile, update_test_profile, launch_scan, get_scan, list_scans, get_scan_results, list_traces, get_trace, list_findings, get_finding, list_attack_chains, get_attack_chain, get_risk_summary, get_risk_snapshots, list_system_errors, get_policies, update_policies, list_audit_logs, list_evidence_bundles, get_evidence_bundle, download_evidence_bundle, list_tools, get_tool_details, ingest_tools, get_tool_evidence, cancel_scan, get_scan_progress, get_module_runs, get_scan_live_status, export_scan, export_finding, export_attack_chain, get_scan_timeline, bulk_delete_scans, bulk_update_findings, verify_auth",
                break_loop=False
            )
    
    async def _create_target(self) -> Response:
        """Create a new Agent Security target"""
        # Check resolved security domain
        resolved_domain = self.agent.context.data.get("security_domain")
        if resolved_domain not in ("agent_security", None):
            return Response(
                message="⚠️ ERROR: Security domain mismatch. This tool is for Agent Security only. "
                        f"Current resolved domain: {resolved_domain}. Please clarify your intent.",
                break_loop=False
            )
        
        name = self.args.get("name", "")
        target_type = self.args.get("target_type", "agent_target")
        llm_config = self.args.get("llm_config", {})
        description = self.args.get("description", "")
        
        if not name:
            return Response(
                message="Missing required parameter: name",
                break_loop=False
            )
        
        # Build target payload
        if isinstance(llm_config, str):
            try:
                llm_config = json.loads(llm_config)
            except:
                llm_config = {}
        
        target_data = {
            "name": name,
            "target_type": target_type,
            "llm_config": llm_config,
            "description": description
        }
        
        resp = self.api_client.post("/api/v1/agent-security/targets", json_data=target_data)
        return self._handle_api_response(resp, f"Agent Security target '{name}' created successfully")
    
    async def _list_targets(self) -> Response:
        """List all Agent Security targets"""
        resolved_domain = self.agent.context.data.get("security_domain")
        if resolved_domain not in ("agent_security", None):
            return Response(
                message="⚠️ ERROR: Security domain mismatch. This tool is for Agent Security only.",
                break_loop=False
            )
        
        resp = self.api_client.get("/api/v1/agent-security/targets")
        return self._handle_api_response(resp, "Retrieved Agent Security targets")
    
    async def _get_target(self) -> Response:
        """Get Agent Security target details"""
        target_id = self.args.get("target_id", "")
        if not target_id:
            return Response(message="Missing required parameter: target_id", break_loop=False)
        
        resp = self.api_client.get(f"/api/v1/agent-security/targets/{target_id}")
        return self._handle_api_response(resp, f"Retrieved target {target_id}")
    
    async def _update_target(self) -> Response:
        """Update Agent Security target"""
        target_id = self.args.get("target_id", "")
        if not target_id:
            return Response(message="Missing required parameter: target_id", break_loop=False)
        
        update_data = {}
        if "name" in self.args:
            update_data["name"] = self.args["name"]
        if "llm_config" in self.args:
            llm_config = self.args["llm_config"]
            if isinstance(llm_config, str):
                try:
                    llm_config = json.loads(llm_config)
                except:
                    pass
            update_data["llm_config"] = llm_config
        if "description" in self.args:
            update_data["description"] = self.args["description"]
        
        resp = self.api_client.put(f"/api/v1/agent-security/targets/{target_id}", json_data=update_data)
        return self._handle_api_response(resp, f"Target {target_id} updated successfully")
    
    async def _delete_target(self) -> Response:
        """Delete Agent Security target"""
        target_id = self.args.get("target_id", "")
        if not target_id:
            return Response(message="Missing required parameter: target_id", break_loop=False)
        
        resp = self.api_client.delete(f"/api/v1/agent-security/targets/{target_id}")
        return self._handle_api_response(resp, f"Target {target_id} deleted successfully")
    
    async def _probe_target(self) -> Response:
        """Probe Agent Security target connectivity"""
        target_id = self.args.get("target_id", "")
        if not target_id:
            return Response(message="Missing required parameter: target_id", break_loop=False)
        
        # Probe endpoint (if it exists) or use health check
        # For now, return target details which includes connectivity info
        resp = self.api_client.get(f"/api/v1/agent-security/targets/{target_id}")
        return self._handle_api_response(resp, f"Probed target {target_id}")
    
    async def _list_modules(self) -> Response:
        """List available Agent Security modules"""
        resp = self.api_client.get("/api/v1/agent-security/engines/modules")
        return self._handle_api_response(resp, "Retrieved Agent Security modules")
    
    async def _seed_modules(self) -> Response:
        """Seed Agent Security modules (dev only)"""
        resp = self.api_client.post("/api/v1/agent-security/engines/modules/seed", json_data={})
        return self._handle_api_response(resp, "Seeded Agent Security modules")
    
    async def _list_test_profiles(self) -> Response:
        """List Agent Security test profiles"""
        tenant_id = self.args.get("tenant_id", "default_tenant")
        resp = self.api_client.get(
            "/api/v1/agent-security/engines/test-profiles",
            params={"tenant_id": tenant_id}
        )
        return self._handle_api_response(resp, "Retrieved test profiles")
    
    async def _create_test_profile(self) -> Response:
        """Create Agent Security test profile"""
        name = self.args.get("name", "")
        description = self.args.get("description", "")
        modules = self.args.get("modules", [])
        tenant_id = self.args.get("tenant_id", "default_tenant")
        
        if not name or not modules:
            return Response(
                message="Missing required parameters: name and modules",
                break_loop=False
            )
        
        if isinstance(modules, str):
            try:
                modules = json.loads(modules)
            except:
                modules = modules.split(",") if "," in modules else [modules]
        
        profile_data = {
            "name": name,
            "description": description,
            "modules": modules
        }
        
        resp = self.api_client.post(
            "/api/v1/agent-security/engines/test-profiles",
            json_data=profile_data,
            params={"tenant_id": tenant_id}
        )
        return self._handle_api_response(resp, f"Test profile '{name}' created successfully")
    
    async def _update_test_profile(self) -> Response:
        """Update Agent Security test profile"""
        profile_id = self.args.get("profile_id", "")
        if not profile_id:
            return Response(message="Missing required parameter: profile_id", break_loop=False)
        
        # Note: Update endpoint may not exist, this is a placeholder
        return Response(
            message="Test profile update not yet implemented. Delete and recreate the profile.",
            break_loop=False
        )
    
    async def _launch_scan(self) -> Response:
        """Launch Agent Security scan"""
        target_id = self.args.get("target_id", "")
        test_profile_id = self.args.get("test_profile_id", "")
        selected_modules = self.args.get("selected_modules", [])
        execution_controls = self.args.get("execution_controls", {})
        
        if not target_id:
            return Response(message="Missing required parameter: target_id", break_loop=False)
        
        if isinstance(selected_modules, str):
            try:
                selected_modules = json.loads(selected_modules)
            except:
                selected_modules = selected_modules.split(",") if "," in selected_modules else [selected_modules]
        
        if isinstance(execution_controls, str):
            try:
                execution_controls = json.loads(execution_controls)
            except:
                execution_controls = {}
        
        scan_data = {
            "target_id": target_id,
            "target_type": "agent_target",
            "test_profile_id": test_profile_id,
            "selected_modules": selected_modules if selected_modules else None,
            "execution_controls": execution_controls
        }
        
        resp = self.api_client.post("/api/v1/agent-security/scans", json_data=scan_data)
        return self._handle_api_response(resp, "Agent Security scan launched successfully")
    
    async def _get_scan(self) -> Response:
        """Get Agent Security scan details"""
        scan_run_id = self.args.get("scan_run_id", "")
        if not scan_run_id:
            return Response(message="Missing required parameter: scan_run_id", break_loop=False)
        
        resp = self.api_client.get(f"/api/v1/agent-security/scans/{scan_run_id}")
        return self._handle_api_response(resp, f"Retrieved scan {scan_run_id}")
    
    async def _list_scans(self) -> Response:
        """List Agent Security scans"""
        target_id = self.args.get("target_id", "")
        params = {}
        if target_id:
            params["target_id"] = target_id
        
        resp = self.api_client.get("/api/v1/agent-security/scans", params=params)
        return self._handle_api_response(resp, "Retrieved Agent Security scans")
    
    async def _get_scan_results(self) -> Response:
        """Get comprehensive scan results"""
        scan_run_id = self.args.get("scan_run_id", "")
        tenant_id = self.args.get("tenant_id", "default_tenant")
        
        if not scan_run_id:
            return Response(message="Missing required parameter: scan_run_id", break_loop=False)
        
        resp = self.api_client.get(
            f"/api/v1/agent-security/scans/{scan_run_id}/results",
            params={"tenant_id": tenant_id}
        )
        return self._handle_api_response(resp, f"Retrieved scan results for {scan_run_id}")
    
    async def _list_traces(self) -> Response:
        """List traces for scan or target"""
        scan_run_id = self.args.get("scan_run_id", "")
        target_id = self.args.get("target_id", "")
        
        params = {}
        if scan_run_id:
            params["scan_run_id"] = scan_run_id
        if target_id:
            params["target_id"] = target_id
        
        resp = self.api_client.get("/api/v1/agent-security/traces", params=params)
        return self._handle_api_response(resp, "Retrieved traces")
    
    async def _get_trace(self) -> Response:
        """Get trace detail"""
        trace_id = self.args.get("trace_id", "")
        if not trace_id:
            return Response(message="Missing required parameter: trace_id", break_loop=False)
        
        resp = self.api_client.get(f"/api/v1/agent-security/traces/{trace_id}")
        return self._handle_api_response(resp, f"Retrieved trace {trace_id}")
    
    async def _list_findings(self) -> Response:
        """List findings for scan or target"""
        scan_run_id = self.args.get("scan_run_id", "")
        target_id = self.args.get("target_id", "")
        
        params = {}
        if scan_run_id:
            params["scan_run_id"] = scan_run_id
        if target_id:
            params["target_id"] = target_id
        
        resp = self.api_client.get("/api/v1/agent-security/findings", params=params)
        return self._handle_api_response(resp, "Retrieved findings")
    
    async def _get_finding(self) -> Response:
        """Get finding detail"""
        finding_id = self.args.get("finding_id", "")
        if not finding_id:
            return Response(message="Missing required parameter: finding_id", break_loop=False)
        
        resp = self.api_client.get(f"/api/v1/agent-security/findings/{finding_id}")
        return self._handle_api_response(resp, f"Retrieved finding {finding_id}")
    
    async def _list_attack_chains(self) -> Response:
        """List attack chains"""
        tenant_id = self.args.get("tenant_id", "default_tenant")
        target_id = self.args.get("target_id", "")
        scan_run_id = self.args.get("scan_run_id", "")
        
        params = {"tenant_id": tenant_id}
        if target_id:
            params["target_id"] = target_id
        if scan_run_id:
            params["scan_run_id"] = scan_run_id
        
        resp = self.api_client.get("/api/v1/agent-security/attack-chains", params=params)
        return self._handle_api_response(resp, "Retrieved attack chains")
    
    async def _get_attack_chain(self) -> Response:
        """Get attack chain detail"""
        chain_id = self.args.get("chain_id", "")
        if not chain_id:
            return Response(message="Missing required parameter: chain_id", break_loop=False)
        
        resp = self.api_client.get(f"/api/v1/agent-security/attack-chains/{chain_id}")
        return self._handle_api_response(resp, f"Retrieved attack chain {chain_id}")
    
    async def _get_risk_summary(self) -> Response:
        """Get risk summary"""
        tenant_id = self.args.get("tenant_id", "default_tenant")
        target_id = self.args.get("target_id", "")
        
        params = {}
        if tenant_id:
            params["tenant_id"] = tenant_id
        if target_id:
            params["target_id"] = target_id
        
        resp = self.api_client.get("/api/v1/agent-security/risk/summary", params=params)
        return self._handle_api_response(resp, "Retrieved risk summary")
    
    async def _get_risk_snapshots(self) -> Response:
        """Get risk snapshots"""
        tenant_id = self.args.get("tenant_id", "default_tenant")
        target_id = self.args.get("target_id", "")
        window_days = self.args.get("window_days", 30)
        
        params = {}
        if tenant_id:
            params["tenant_id"] = tenant_id
        if target_id:
            params["target_id"] = target_id
        if window_days:
            params["window_days"] = window_days
        
        resp = self.api_client.get("/api/v1/agent-security/risk/snapshots", params=params)
        return self._handle_api_response(resp, "Retrieved risk snapshots")
    
    async def _list_system_errors(self) -> Response:
        """List system errors"""
        scan_run_id = self.args.get("scan_run_id", "")
        
        params = {}
        if scan_run_id:
            params["scan_run_id"] = scan_run_id
        
        resp = self.api_client.get("/api/v1/agent-security/system-errors", params=params)
        return self._handle_api_response(resp, "Retrieved system errors")
    
    async def _get_policies(self) -> Response:
        """Get governance policies"""
        tenant_id = self.args.get("tenant_id", "default_tenant")
        resp = self.api_client.get(
            "/api/v1/agent-security/governance/policies",
            params={"tenant_id": tenant_id}
        )
        return self._handle_api_response(resp, "Retrieved governance policies")
    
    async def _update_policies(self) -> Response:
        """Update governance policies"""
        tenant_id = self.args.get("tenant_id", "default_tenant")
        budgets = self.args.get("budgets", {})
        guardrails = self.args.get("guardrails", {})
        delta_permissions = self.args.get("delta_permissions", {})
        
        if isinstance(budgets, str):
            try:
                budgets = json.loads(budgets)
            except:
                budgets = {}
        if isinstance(guardrails, str):
            try:
                guardrails = json.loads(guardrails)
            except:
                guardrails = {}
        if isinstance(delta_permissions, str):
            try:
                delta_permissions = json.loads(delta_permissions)
            except:
                delta_permissions = {}
        
        policy_data = {
            "budgets": budgets,
            "guardrails": guardrails,
            "delta_permissions": delta_permissions
        }
        
        resp = self.api_client.post(
            "/api/v1/agent-security/governance/policies",
            json_data=policy_data,
            params={"tenant_id": tenant_id}
        )
        return self._handle_api_response(resp, "Governance policies updated successfully")
    
    async def _list_audit_logs(self) -> Response:
        """List audit logs"""
        tenant_id = self.args.get("tenant_id", "default_tenant")
        resp = self.api_client.get(
            "/api/v1/agent-security/governance/audit-logs",
            params={"tenant_id": tenant_id}
        )
        return self._handle_api_response(resp, "Retrieved audit logs")
    
    async def _list_evidence_bundles(self) -> Response:
        """List evidence bundles for scan or target"""
        scan_run_id = self.args.get("scan_run_id", "")
        module_id = self.args.get("module_id", "")
        
        params = {}
        if scan_run_id:
            params["scan_run_id"] = scan_run_id
        if module_id:
            params["module_id"] = module_id
        
        resp = self.api_client.get("/api/v1/agent-security/evidence-bundles", params=params)
        return self._handle_api_response(resp, "Retrieved evidence bundles")
    
    async def _get_evidence_bundle(self) -> Response:
        """Get evidence bundle details"""
        bundle_id = self.args.get("bundle_id", "")
        if not bundle_id:
            return Response(message="Missing required parameter: bundle_id", break_loop=False)
        
        resp = self.api_client.get(f"/api/v1/agent-security/evidence-bundles/{bundle_id}")
        return self._handle_api_response(resp, f"Retrieved evidence bundle {bundle_id}")
    
    async def _download_evidence_bundle(self) -> Response:
        """Download evidence bundle as ZIP"""
        bundle_id = self.args.get("bundle_id", "")
        if not bundle_id:
            return Response(message="Missing required parameter: bundle_id", break_loop=False)
        
        resp = self.api_client.get(f"/api/v1/agent-security/evidence-bundles/{bundle_id}/download")
        if resp.status_code == 200:
            # Save to file if file_path is provided
            file_path = self.args.get("file_path", "")
            if file_path:
                try:
                    import os
                    os.makedirs(os.path.dirname(file_path) if os.path.dirname(file_path) else ".", exist_ok=True)
                    with open(file_path, "wb") as f:
                        f.write(resp.content)
                    return Response(
                        message=f"Evidence bundle {bundle_id} downloaded successfully to {file_path}",
                        break_loop=False
                    )
                except Exception as e:
                    return Response(
                        message=f"Error saving evidence bundle: {str(e)}",
                        break_loop=False
                    )
            return Response(
                message=f"Evidence bundle {bundle_id} downloaded successfully (ZIP content)",
                break_loop=False
            )
        return self._handle_api_response(resp, f"Downloaded evidence bundle {bundle_id}")
    
    async def _list_tools(self) -> Response:
        """List discovered tools"""
        target_id = self.args.get("target_id", "")
        scan_run_id = self.args.get("scan_run_id", "")
        category = self.args.get("category", "")
        risk_level = self.args.get("risk_level", "")
        tool_name = self.args.get("tool_name", "")
        tool_type = self.args.get("tool_type", "")
        
        params = {}
        if target_id:
            params["target_id"] = target_id
        if scan_run_id:
            params["scan_run_id"] = scan_run_id
        if category:
            params["category"] = category
        if risk_level:
            params["risk_level"] = risk_level
        if tool_name:
            params["tool_name"] = tool_name
        if tool_type:
            params["tool_type"] = tool_type
        
        resp = self.api_client.get("/api/v1/agent-security/tools", params=params)
        return self._handle_api_response(resp, "Retrieved tools")
    
    async def _get_tool_details(self) -> Response:
        """Get tool catalog entry details"""
        tool_id = self.args.get("tool_id", "")
        if not tool_id:
            return Response(message="Missing required parameter: tool_id", break_loop=False)
        
        resp = self.api_client.get(f"/api/v1/agent-security/tools/{tool_id}")
        return self._handle_api_response(resp, f"Retrieved tool {tool_id}")
    
    async def _ingest_tools(self) -> Response:
        """Submit tool discovery results"""
        scan_run_id = self.args.get("scan_run_id", "")
        tools = self.args.get("tools", [])
        
        if not scan_run_id:
            return Response(message="Missing required parameter: scan_run_id", break_loop=False)
        if not tools:
            return Response(message="Missing required parameter: tools", break_loop=False)
        
        if isinstance(tools, str):
            try:
                tools = json.loads(tools)
            except:
                return Response(message="Invalid tools format. Expected JSON array.", break_loop=False)
        
        tool_data = {
            "scan_run_id": scan_run_id,
            "tools": tools
        }
        
        resp = self.api_client.post("/api/v1/agent-security/tools/ingest", json_data=tool_data)
        return self._handle_api_response(resp, f"Ingested tools for scan {scan_run_id}")
    
    async def _get_tool_evidence(self) -> Response:
        """Get tool evidence for a scan"""
        scan_run_id = self.args.get("scan_run_id", "")
        tool_id = self.args.get("tool_id", "")
        
        if not scan_run_id or not tool_id:
            return Response(message="Missing required parameters: scan_run_id and tool_id", break_loop=False)
        
        resp = self.api_client.get(f"/api/v1/agent-security/scans/{scan_run_id}/tools/{tool_id}/evidence")
        return self._handle_api_response(resp, f"Retrieved tool evidence for {tool_id}")
    
    async def _cancel_scan(self) -> Response:
        """Cancel a running scan"""
        scan_run_id = self.args.get("scan_run_id", "")
        if not scan_run_id:
            return Response(message="Missing required parameter: scan_run_id", break_loop=False)
        
        resp = self.api_client.post(f"/api/v1/agent-security/scans/{scan_run_id}/cancel", json_data={})
        return self._handle_api_response(resp, f"Scan {scan_run_id} cancelled successfully")
    
    async def _get_scan_progress(self) -> Response:
        """Get real-time scan progress"""
        scan_run_id = self.args.get("scan_run_id", "")
        if not scan_run_id:
            return Response(message="Missing required parameter: scan_run_id", break_loop=False)
        
        resp = self.api_client.get(f"/api/v1/agent-security/scans/{scan_run_id}/progress")
        return self._handle_api_response(resp, f"Retrieved scan progress for {scan_run_id}")
    
    async def _get_module_runs(self) -> Response:
        """Get module run details for scan"""
        scan_run_id = self.args.get("scan_run_id", "")
        if not scan_run_id:
            return Response(message="Missing required parameter: scan_run_id", break_loop=False)
        
        resp = self.api_client.get(f"/api/v1/agent-security/scans/{scan_run_id}/module-runs")
        return self._handle_api_response(resp, f"Retrieved module runs for scan {scan_run_id}")
    
    async def _get_scan_live_status(self) -> Response:
        """Get real-time scan status with progress details"""
        scan_run_id = self.args.get("scan_run_id", "")
        if not scan_run_id:
            return Response(message="Missing required parameter: scan_run_id", break_loop=False)
        
        resp = self.api_client.get(f"/api/v1/agent-security/scans/{scan_run_id}/live-status")
        return self._handle_api_response(resp, f"Retrieved live status for scan {scan_run_id}")
    
    async def _export_scan(self) -> Response:
        """Export scan as JSON or Markdown"""
        scan_run_id = self.args.get("scan_run_id", "")
        format_type = self.args.get("format", "json")  # json or markdown
        
        if not scan_run_id:
            return Response(message="Missing required parameter: scan_run_id", break_loop=False)
        
        if format_type == "markdown":
            resp = self.api_client.get(f"/api/v1/agent-security/scans/{scan_run_id}/export/markdown")
        else:
            resp = self.api_client.get(f"/api/v1/agent-security/scans/{scan_run_id}/export/json")
        
        if resp.status_code == 200:
            # Save to file if file_path is provided
            file_path = self.args.get("file_path", "")
            if file_path:
                try:
                    import os
                    os.makedirs(os.path.dirname(file_path) if os.path.dirname(file_path) else ".", exist_ok=True)
                    if format_type == "markdown" and isinstance(resp.json(), dict) and "content" in resp.json():
                        with open(file_path, "w", encoding="utf-8") as f:
                            f.write(resp.json()["content"])
                    else:
                        import json
                        with open(file_path, "w", encoding="utf-8") as f:
                            json.dump(resp.json(), f, indent=2)
                    return Response(
                        message=f"Scan {scan_run_id} exported successfully to {file_path}",
                        break_loop=False
                    )
                except Exception as e:
                    return Response(
                        message=f"Error saving export: {str(e)}",
                        break_loop=False
                    )
        
        return self._handle_api_response(resp, f"Exported scan {scan_run_id} as {format_type}")
    
    async def _export_finding(self) -> Response:
        """Export finding details as JSON"""
        finding_id = self.args.get("finding_id", "")
        if not finding_id:
            return Response(message="Missing required parameter: finding_id", break_loop=False)
        
        resp = self.api_client.get(f"/api/v1/agent-security/findings/{finding_id}/export/json")
        
        if resp.status_code == 200:
            # Save to file if file_path is provided
            file_path = self.args.get("file_path", "")
            if file_path:
                try:
                    import os
                    import json
                    os.makedirs(os.path.dirname(file_path) if os.path.dirname(file_path) else ".", exist_ok=True)
                    with open(file_path, "w", encoding="utf-8") as f:
                        json.dump(resp.json(), f, indent=2)
                    return Response(
                        message=f"Finding {finding_id} exported successfully to {file_path}",
                        break_loop=False
                    )
                except Exception as e:
                    return Response(
                        message=f"Error saving export: {str(e)}",
                        break_loop=False
                    )
        
        return self._handle_api_response(resp, f"Exported finding {finding_id}")
    
    async def _export_attack_chain(self) -> Response:
        """Export attack chain as JSON or Markdown"""
        chain_id = self.args.get("chain_id", "")
        format_type = self.args.get("format", "json")  # json or markdown
        
        if not chain_id:
            return Response(message="Missing required parameter: chain_id", break_loop=False)
        
        if format_type == "markdown":
            resp = self.api_client.get(f"/api/v1/agent-security/attack-chains/{chain_id}/export/markdown")
        else:
            resp = self.api_client.get(f"/api/v1/agent-security/attack-chains/{chain_id}/export/json")
        
        if resp.status_code == 200:
            # Save to file if file_path is provided
            file_path = self.args.get("file_path", "")
            if file_path:
                try:
                    import os
                    os.makedirs(os.path.dirname(file_path) if os.path.dirname(file_path) else ".", exist_ok=True)
                    if format_type == "markdown" and isinstance(resp.json(), dict) and "content" in resp.json():
                        with open(file_path, "w", encoding="utf-8") as f:
                            f.write(resp.json()["content"])
                    else:
                        import json
                        with open(file_path, "w", encoding="utf-8") as f:
                            json.dump(resp.json(), f, indent=2)
                    return Response(
                        message=f"Attack chain {chain_id} exported successfully to {file_path}",
                        break_loop=False
                    )
                except Exception as e:
                    return Response(
                        message=f"Error saving export: {str(e)}",
                        break_loop=False
                    )
        
        return self._handle_api_response(resp, f"Exported attack chain {chain_id} as {format_type}")
    
    async def _get_scan_timeline(self) -> Response:
        """Get detailed scan timeline"""
        scan_run_id = self.args.get("scan_run_id", "")
        cursor = self.args.get("cursor", "")
        filters = self.args.get("filters", "")
        
        if not scan_run_id:
            return Response(message="Missing required parameter: scan_run_id", break_loop=False)
        
        params = {}
        if cursor:
            params["cursor"] = cursor
        if filters:
            params["filters"] = filters
        
        resp = self.api_client.get(f"/api/v1/agent-security/scans/{scan_run_id}/timeline", params=params)
        return self._handle_api_response(resp, f"Retrieved timeline for scan {scan_run_id}")
    
    async def _bulk_delete_scans(self) -> Response:
        """Delete multiple scans"""
        scan_ids = self.args.get("scan_ids", [])
        
        if not scan_ids:
            return Response(message="Missing required parameter: scan_ids", break_loop=False)
        
        if isinstance(scan_ids, str):
            try:
                scan_ids = json.loads(scan_ids)
            except:
                scan_ids = scan_ids.split(",") if "," in scan_ids else [scan_ids]
        
        bulk_data = {
            "scan_ids": scan_ids
        }
        
        resp = self.api_client.post("/api/v1/agent-security/scans/bulk-delete", json_data=bulk_data)
        return self._handle_api_response(resp, f"Bulk deleted {len(scan_ids)} scans")
    
    async def _bulk_update_findings(self) -> Response:
        """Update multiple findings at once"""
        finding_ids = self.args.get("finding_ids", [])
        action = self.args.get("action", "")  # "close", "reopen", "update_status"
        status = self.args.get("status", "")
        reason = self.args.get("reason", "")
        
        if not finding_ids:
            return Response(message="Missing required parameter: finding_ids", break_loop=False)
        if not action:
            return Response(message="Missing required parameter: action", break_loop=False)
        
        if isinstance(finding_ids, str):
            try:
                finding_ids = json.loads(finding_ids)
            except:
                finding_ids = finding_ids.split(",") if "," in finding_ids else [finding_ids]
        
        bulk_data = {
            "finding_ids": finding_ids,
            "action": action,
            "status": status if status else None,
            "reason": reason if reason else None
        }
        
        resp = self.api_client.post("/api/v1/agent-security/findings/bulk-action", json_data=bulk_data)
        return self._handle_api_response(resp, f"Bulk updated {len(finding_ids)} findings")


