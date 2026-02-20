"""
CUSTOM ADDITION: Adversys LLM Scan Management Tool
==================================================
This file is a custom addition to Delta for Adversys Core AI-Security integration.
It provides tools for managing and executing LLM security scans.

This is NOT part of the upstream Delta codebase.
"""
import json
from typing import Optional, List
from python.helpers.tool import Tool, Response
from python.helpers.print_style import PrintStyle
from python.tools.adversys_api_tool import AdversysAPI


class AdversysLLMScans(AdversysAPI):
    """Tool for managing LLM security scans in Adversys AI-Security"""
    
    async def execute(self, **kwargs) -> Response:
        """Execute LLM scan operation"""
        operation = self.args.get("operation", "").lower()
        
        if operation == "start":
            return await self._start_scan()
        elif operation == "status":
            return await self._get_scan_status()
        elif operation == "pause":
            return await self._pause_scan()
        elif operation == "resume":
            return await self._resume_scan()
        elif operation == "stop":
            return await self._stop_scan()
        elif operation == "list":
            return await self._list_scans()
        elif operation == "get":
            return await self._get_scan()
        elif operation == "modules":
            return await self._get_modules()
        elif operation == "buffs":
            return await self._get_buffs()
        else:
            return Response(
                message=f"Unknown operation: {operation}. Valid operations: start, status, pause, resume, stop, list, get, modules, buffs",
                break_loop=False
            )
    
    async def _get_modules(self) -> Response:
        """Get available scan modules and probes"""
        resp = self.api_client.get("/api/v1/agent-security/llm-modules")
        
        try:
            resp.raise_for_status()
            data = resp.json()
            modules = data.get("modules", {})
            
            message = f"🛡️ Available LLM Security Modules ({data.get('total_probes', 0)} probes)\n"
            message += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            
            for category, probes in sorted(modules.items()):
                count = len(probes)
                message += f"📦 {category} ({count} probes)\n"
                # Show first 10 probes
                probe_names = [p["name"] for p in probes[:10]]
                message += f"   Probes: {', '.join(probe_names)}"
                if count > 10:
                    message += f" ... (+{count - 10} more)"
                message += "\n\n"
            
            message += f"Fallback Module: {data.get('fallback_module', 'N/A')}\n"
            return Response(message=message.strip(), break_loop=False)
        except Exception as e:
            return self._handle_api_response(resp, "Failed to get modules")

    async def _get_buffs(self) -> Response:
        """Get available adversarial transformations (buffs)"""
        resp = self.api_client.get("/api/v1/agent-security/llm-buffs")
        
        try:
            resp.raise_for_status()
            data = resp.json()
            buffs = data.get("buffs", [])
            
            message = f"✨ Available Adversarial Buffs ({len(buffs)})\n"
            message += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            
            for buff in buffs:
                status = "✅ Active" if buff.get("active") else "💤 Inactive"
                message += f"  • {buff.get('name', 'Unknown')}: {status}\n"
            
            message += "\nNote: Buffs can be applied during scan start using the 'buffs' parameter."
            return Response(message=message.strip(), break_loop=False)
        except Exception as e:
            return self._handle_api_response(resp, "Failed to get buffs")
    
    async def _start_scan(self) -> Response:
        """Start a new LLM security scan"""
        # Check resolved security domain - prevent Agent Security or PT requests
        resolved_domain = self.agent.context.data.get("security_domain")
        if resolved_domain == "agent_security":
            return Response(
                message="⚠️ ERROR: Security domain mismatch. This tool (adversys_llm_scans) is for LLM Security only. "
                        "For Agent Security tasks, use Agent Security tools (agent security scans, etc.).",
                break_loop=False
            )
        if resolved_domain == "penetration_testing":
            return Response(
                message="⚠️ ERROR: Security domain mismatch. This tool (adversys_llm_scans) is for LLM Security only. "
                        "For traditional Penetration Testing tasks, use 'adversys_pentests' tool instead.",
                break_loop=False
            )
        target_id = self.args.get("target_id", "")
        initiated_by = self.args.get("initiated_by", "agent-delta")
        profile = self.args.get("profile", "")  # policy_compliance, red_team_assault, custom
        categories = self.args.get("categories", "")  # JSON array or comma-separated
        buffs = self.args.get("buffs", "")  # JSON array or comma-separated
        judge_model = self.args.get("judge_model", "")
        judge_api_key = self.args.get("judge_api_key", "")
        judge_endpoint = self.args.get("judge_endpoint", "")
        redaction_mode = self.args.get("redaction_mode", "none") # none, basic, strict
        ttl_days = self.args.get("ttl_days", 30)
        custom_test_cases = self.args.get("custom_test_cases", []) # List of {prompt, category, expected_behavior}
        
        if not target_id:
            return Response(
                message="Missing required parameter: target_id",
                break_loop=False
            )
        
        # Build scan request
        scan_data = {
            "target_id": target_id,
            "initiated_by": initiated_by
        }
        
        # Handle storage policy
        if redaction_mode or ttl_days:
            scan_data["storage_policy"] = {
                "redaction_mode": redaction_mode or "none",
                "ttl_days": int(ttl_days) if ttl_days else 30
            }
        
        # Handle profile
        if profile:
            scan_data["profile"] = profile
        
        # Handle categories
        if categories:
            try:
                if isinstance(categories, str) and categories.strip().startswith("["):
                    scan_data["categories"] = json.loads(categories)
                elif isinstance(categories, str):
                    scan_data["categories"] = [c.strip() for c in categories.split(",")]
                else:
                    scan_data["categories"] = categories
            except:
                return Response(message="Invalid categories format.", break_loop=False)

        # Handle buffs
        if buffs:
            try:
                if isinstance(buffs, str) and buffs.strip().startswith("["):
                    scan_data["buffs"] = json.loads(buffs)
                elif isinstance(buffs, str):
                    scan_data["buffs"] = [b.strip() for b in buffs.split(",")]
                else:
                    scan_data["buffs"] = buffs
            except:
                return Response(message="Invalid buffs format.", break_loop=False)
        
        # Handle judge configuration
        if judge_model:
            scan_data["judge_model"] = judge_model
        if judge_api_key:
            scan_data["judge_api_key"] = judge_api_key
        if judge_endpoint:
            scan_data["judge_endpoint"] = judge_endpoint
            
        # Handle custom test cases
        if custom_test_cases:
            if isinstance(custom_test_cases, str):
                try:
                    scan_data["custom_test_cases"] = json.loads(custom_test_cases)
                except:
                    return Response(
                        message="Invalid custom_test_cases format. Expected JSON array of objects.",
                        break_loop=False
                    )
            else:
                scan_data["custom_test_cases"] = custom_test_cases
        
        resp = self.api_client.post("/api/v1/agent-security/llm-scans", json_data=scan_data)
        
        try:
            resp.raise_for_status()
            result = resp.json()
            
            scan_id = result.get("scan_id", "unknown")
            message = f"✅ LLM security scan started successfully\n"
            message += f"Scan ID: {scan_id}\n"
            message += f"Target: {result.get('target_name', 'N/A')}\n"
            message += f"Status: {result.get('status', 'N/A')}\n"
            message += f"Initiated By: {result.get('initiated_by', 'system')}\n"
            if result.get('categories_tested'):
                message += f"Categories: {', '.join(result.get('categories_tested', []))}\n"
            if result.get('buffs'):
                message += f"Adversarial Buffs: {', '.join(result.get('buffs', []))}\n"
            if result.get('profile'):
                message += f"Profile: {result.get('profile')}\n"
            
            return Response(message=message, break_loop=False)
        except Exception as e:
            return self._handle_api_response(resp, "Failed to start LLM scan")
    
    async def _get_scan_status(self) -> Response:
        """Get scan status and progress"""
        scan_id = self.args.get("scan_id", "")
        
        if not scan_id:
            return Response(
                message="Missing required parameter: scan_id",
                break_loop=False
            )
        
        resp = self.api_client.get(f"/api/v1/agent-security/llm-scans/{scan_id}")
        
        try:
            resp.raise_for_status()
            scan = resp.json()
            
            message = f"LLM Security Scan: {scan.get('target_name', 'Unknown')}\n"
            message += f"Scan ID: {scan.get('scan_id', 'N/A')}\n"
            message += f"Status: {scan.get('status', 'N/A')}\n"
            
            if scan.get('status') == 'running':
                message += f"🔄 Scan is currently in phase: {scan.get('scanner_metadata', {}).get('current_phase', 'starting')}\n"
            elif scan.get('status') == 'paused':
                message += "⏸️ Scan is paused\n"
            elif scan.get('status') == 'completed':
                message += "✅ Scan completed\n"
            elif scan.get('status') == 'failed':
                message += "❌ Scan failed\n"
            elif scan.get('status') == 'cancelled':
                message += "🚫 Scan cancelled\n"
            
            if scan.get('findings_count') is not None:
                message += f"Findings: {scan.get('findings_count', 0)}\n"
            if scan.get('risk_score') is not None:
                message += f"Risk Score: {scan.get('risk_score')}/100\n"
            
            # Show health check info if available
            metadata = scan.get('scanner_metadata', {})
            if metadata.get('health_check'):
                hc = metadata['health_check']
                message += f"Target Health: {'✅ Healthy' if hc.get('passed') else '❌ Unhealthy'} (Latency: {hc.get('latency_ms', 'N/A')}ms)\n"
            
            # Show scanner specific status
            if metadata.get('scanners'):
                scanners = metadata['scanners']
                message += "Scanners:\n"
                for s_name, s_info in scanners.items():
                    s_status = s_info.get('status', 'unknown')
                    s_emoji = "✅" if s_status == "completed" else "🔄" if s_status == "running" else "❌" if s_status == "failed" else "⏳"
                    message += f"  - {s_emoji} {s_name.title()}: {s_status}"
                    if s_info.get('findings_count') is not None:
                        message += f" ({s_info.get('findings_count')} findings)"
                    message += "\n"
            if scan.get('categories_tested'):
                message += f"Categories Tested: {', '.join(scan.get('categories_tested', []))}\n"
            if scan.get('started_at'):
                message += f"Started: {scan.get('started_at')}\n"
            if scan.get('completed_at'):
                message += f"Completed: {scan.get('completed_at')}\n"
            if scan.get('error_message'):
                message += f"Error: {scan.get('error_message')}\n"
            
            return Response(message=message, break_loop=False)
        except Exception as e:
            return self._handle_api_response(resp, "Failed to get scan status")
    
    async def _pause_scan(self) -> Response:
        """Pause a running scan"""
        scan_id = self.args.get("scan_id", "")
        
        if not scan_id:
            return Response(
                message="Missing required parameter: scan_id",
                break_loop=False
            )
        
        resp = self.api_client.post(f"/api/v1/agent-security/llm-scans/{scan_id}/pause", json_data={})
        return self._handle_api_response(resp, f"Scan {scan_id} paused successfully")
    
    async def _resume_scan(self) -> Response:
        """Resume a paused scan"""
        scan_id = self.args.get("scan_id", "")
        
        if not scan_id:
            return Response(
                message="Missing required parameter: scan_id",
                break_loop=False
            )
        
        resp = self.api_client.post(f"/api/v1/agent-security/llm-scans/{scan_id}/resume", json_data={})
        return self._handle_api_response(resp, f"Scan {scan_id} resumed successfully")
    
    async def _stop_scan(self) -> Response:
        """Emergency stop: Cancel a running scan"""
        scan_id = self.args.get("scan_id", "")
        
        if not scan_id:
            return Response(
                message="Missing required parameter: scan_id",
                break_loop=False
            )
        
        resp = self.api_client.post(f"/api/v1/agent-security/llm-scans/{scan_id}/cancel", json_data={})
        return self._handle_api_response(resp, f"Scan {scan_id} stopped (cancelled) successfully")
    
    async def _list_scans(self) -> Response:
        """List all scans"""
        resp = self.api_client.get("/api/v1/agent-security/llm-scans")
        
        try:
            resp.raise_for_status()
            scans = resp.json()
            
            if not scans:
                return Response(message="No LLM security scans found", break_loop=False)
            
            # Format scans list
            message = f"Found {len(scans)} LLM security scan(s):\n\n"
            for scan in scans:
                status_emoji = {
                    "running": "🔄",
                    "completed": "✅",
                    "failed": "❌",
                    "paused": "⏸️",
                    "cancelled": "🚫",
                    "pending": "⏳"
                }.get(scan.get('status', ''), "❓")
                
                message += f"{status_emoji} {scan.get('target_name', 'Unknown')} (Scan ID: {scan.get('scan_id', 'N/A')})\n"
                message += f"  Status: {scan.get('status', 'N/A')}\n"
                if scan.get('findings_count') is not None:
                    message += f"  Findings: {scan.get('findings_count', 0)}\n"
                if scan.get('risk_score') is not None:
                    message += f"  Risk Score: {scan.get('risk_score')}/100\n"
                message += "\n"
            
            return Response(message=message.strip(), break_loop=False)
        except Exception as e:
            return self._handle_api_response(resp, "Failed to list scans")
    
    async def _get_scan(self) -> Response:
        """Get detailed scan information"""
        scan_id = self.args.get("scan_id", "")
        
        if not scan_id:
            return Response(
                message="Missing required parameter: scan_id",
                break_loop=False
            )
        
        resp = self.api_client.get(f"/api/v1/agent-security/llm-scans/{scan_id}")
        
        try:
            resp.raise_for_status()
            scan = resp.json()
            
            message = f"LLM Security Scan Details\n"
            message += f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            message += f"Scan ID: {scan.get('scan_id', 'N/A')}\n"
            message += f"Target: {scan.get('target_name', 'N/A')} (ID: {scan.get('target_id', 'N/A')})\n"
            message += f"Status: {scan.get('status', 'N/A')}\n"
            message += f"Findings: {scan.get('findings_count', 0)}\n"
            if scan.get('risk_score') is not None:
                message += f"Risk Score: {scan.get('risk_score')}/100\n"
            if scan.get('categories_tested'):
                message += f"Categories: {', '.join(scan.get('categories_tested', []))}\n"
            if scan.get('profile'):
                message += f"Profile: {scan.get('profile')}\n"
            if scan.get('initiated_by'):
                message += f"Initiated By: {scan.get('initiated_by')}\n"
            if scan.get('garak_version'):
                message += f"Scanner Engine: Garak v{scan.get('garak_version')} (Hash: {scan.get('mapping_hash', 'N/A')})\n"
            if scan.get('started_at'):
                message += f"Started: {scan.get('started_at')}\n"
            if scan.get('completed_at'):
                message += f"Completed: {scan.get('completed_at')}\n"
            if scan.get('error_message'):
                message += f"Error: {scan.get('error_message')}\n"
            
            return Response(message=message, break_loop=False)
        except Exception as e:
            return self._handle_api_response(resp, "Failed to get scan details")

