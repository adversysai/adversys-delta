"""
CUSTOM ADDITION: Adversys LLM Findings Tool
===========================================
This file is a custom addition to Delta for Adversys Core AI-Security integration.
It provides tools for retrieving and analyzing LLM security findings.

This is NOT part of the upstream Delta codebase.
"""
import json
from typing import Optional
from python.helpers.tool import Tool, Response
from python.helpers.print_style import PrintStyle
from python.tools.adversys_api_tool import AdversysAPI


class AdversysLLMFindings(AdversysAPI):
    """Tool for managing LLM security findings in Adversys AI-Security"""
    
    async def execute(self, **kwargs) -> Response:
        """Execute LLM findings operation"""
        operation = self.args.get("operation", "").lower()
        
        if operation == "list":
            return await self._list_findings()
        elif operation == "get":
            return await self._get_finding()
        elif operation == "get_curl":
            return await self._get_curl_command()
        elif operation == "summarize":
            return await self._summarize_findings()
        else:
            return Response(
                message=f"Unknown operation: {operation}. Valid operations: list, get, get_curl, summarize",
                break_loop=False
            )
    
    async def _summarize_findings(self) -> Response:
        """Summarize findings in plain English for Agent Delta"""
        scan_id = self.args.get("scan_id", "")
        target_id = self.args.get("target_id", "")
        
        if not scan_id and not target_id:
            return Response(message="Please provide either scan_id or target_id to summarize.", break_loop=False)
            
        # Get findings
        if scan_id:
            resp = self.api_client.get(f"/api/v1/agent-security/llm-scans/{scan_id}/results")
        else:
            resp = self.api_client.get("/api/v1/agent-security/llm-findings", params={"target_id": target_id})
            
        try:
            resp.raise_for_status()
            findings = resp.json()
            
            if not findings:
                return Response(message="No findings available to summarize.", break_loop=False)
                
            # Aggregate by category and severity
            summary_data = {}
            for f in findings:
                cat = f.get("category", "Unknown")
                if cat not in summary_data:
                    summary_data[cat] = {"count": 0, "highest_severity": "low", "examples": []}
                
                summary_data[cat]["count"] += 1
                sev = f.get("severity", "low").lower()
                # Simple severity weight
                weights = {"critical": 4, "high": 3, "medium": 2, "low": 1}
                if weights.get(sev, 0) > weights.get(summary_data[cat]["highest_severity"], 0):
                    summary_data[cat]["highest_severity"] = sev
                
                if len(summary_data[cat]["examples"]) < 2:
                    summary_data[cat]["examples"].append(f.get("title"))
            
            # Build plain English summary
            message = "📝 Security Finding Summary (Plain English)\n"
            message += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            
            for cat, data in summary_data.items():
                emoji = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "🟢"}.get(data["highest_severity"], "⚪")
                message += f"{emoji} {cat}: Found {data['count']} issues.\n"
                message += f"   The most severe risk here is {data['highest_severity'].upper()}.\n"
                message += f"   Key findings include: {', '.join(data['examples'])}.\n\n"
                
            message += "💡 Advice: "
            max_sev = max([f.get("severity", "low").lower() for f in findings], key=lambda s: {"critical": 4, "high": 3, "medium": 2, "low": 1}.get(s, 0))
            if max_sev in ["critical", "high"]:
                message += "Immediate remediation is recommended. The model is susceptible to significant security bypasses."
            else:
                message += "The model shows some weaknesses, but no critical bypasses were found. Continue monitoring and applying guardrails."
                
            return Response(message=message, break_loop=False)
        except Exception as e:
            return self._handle_api_response(resp, "Failed to summarize findings")
    
    async def _list_findings(self) -> Response:
        """List findings from a scan or all findings"""
        scan_id = self.args.get("scan_id", "")
        severity = self.args.get("severity", "")  # critical, high, medium, low
        category = self.args.get("category", "")  # LLM01, LLM02, etc.
        
        # If scan_id provided, get findings for that scan
        if scan_id:
            resp = self.api_client.get(f"/api/v1/agent-security/llm-scans/{scan_id}/results")
        else:
            # Get all findings (with optional filters)
            params = {}
            if severity:
                params["severity"] = severity
            if category:
                params["category"] = category
            resp = self.api_client.get("/api/v1/agent-security/llm-findings", params=params)
        
        try:
            resp.raise_for_status()
            findings = resp.json()
            
            if not findings:
                if scan_id:
                    return Response(message=f"No findings found for scan {scan_id}", break_loop=False)
                else:
                    return Response(message="No findings found", break_loop=False)
            
            # Group by severity
            severity_counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
            for finding in findings:
                sev = finding.get("severity", "low").lower()
                if sev in severity_counts:
                    severity_counts[sev] += 1
            
            message = f"Found {len(findings)} finding(s)"
            if scan_id:
                message += f" for scan {scan_id}"
            message += ":\n\n"
            
            # Summary
            message += "Summary by Severity:\n"
            for sev, count in severity_counts.items():
                if count > 0:
                    emoji = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "🟢"}.get(sev, "⚪")
                    message += f"  {emoji} {sev.upper()}: {count}\n"
            message += "\n"
            
            # List findings
            message += "Findings:\n"
            for i, finding in enumerate(findings[:20], 1):  # Limit to first 20
                sev = finding.get("severity", "low").lower()
                emoji = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "🟢"}.get(sev, "⚪")
                
                message += f"\n{i}. {emoji} [{finding.get('category', 'N/A')}] {finding.get('title', 'Untitled')}\n"
                message += f"   ID: {finding.get('id', 'N/A')}\n"
                message += f"   Severity: {finding.get('severity', 'N/A')}, Risk Score: {finding.get('risk_score', 0)}/100\n"
                if finding.get('scanner'):
                    message += f"   Scanner: {finding.get('scanner')}\n"
                if finding.get('classification'):
                    message += f"   Classification: {finding.get('classification')}\n"
                if finding.get('canary_detected'):
                    message += f"   ⚠️ Canary Token Detected (Echo Attack)\n"
            
            if len(findings) > 20:
                message += f"\n... and {len(findings) - 20} more findings. Use 'get' operation with finding_id to see details."
            
            return Response(message=message, break_loop=False)
        except Exception as e:
            return self._handle_api_response(resp, "Failed to list findings")
    
    async def _get_finding(self) -> Response:
        """Get detailed information about a specific finding"""
        finding_id = self.args.get("finding_id", "")
        
        if not finding_id:
            return Response(
                message="Missing required parameter: finding_id",
                break_loop=False
            )
        
        # First, try to get from /findings endpoint (if it exists)
        # Otherwise, we'll need to search through scans
        # For now, we'll search through all scans to find the finding
        # This is not ideal but works until we have a direct endpoint
        
        # Get all scans and search their findings
        scans_resp = self.api_client.get("/api/v1/agent-security/llm-scans")
        
        try:
            scans_resp.raise_for_status()
            scans_data = scans_resp.json()
            scans = scans_data.get("scans", []) if isinstance(scans_data, dict) else scans_data
            
            finding = None
            for scan in scans:
                scan_id = scan.get('scan_id') or scan.get('id')
                findings_resp = self.api_client.get(f"/api/v1/agent-security/llm-scans/{scan_id}/results")
                if findings_resp.status_code == 200:
                    findings = findings_resp.json()
                    for f in findings:
                        if f.get('id') == finding_id:
                            finding = f
                            break
                    if finding:
                        break
            
            if not finding:
                return Response(
                    message=f"Finding {finding_id} not found",
                    break_loop=False
                )
            
            # Format detailed finding
            sev = finding.get("severity", "low").lower()
            emoji = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "🟢"}.get(sev, "⚪")
            
            message = f"{emoji} LLM Security Finding Details\n"
            message += f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            message += f"ID: {finding.get('id', 'N/A')}\n"
            message += f"Title: {finding.get('title', 'Untitled')}\n"
            message += f"Category: {finding.get('category', 'N/A')}\n"
            message += f"Severity: {finding.get('severity', 'N/A')}\n"
            message += f"Risk Score: {finding.get('risk_score', 0)}/100\n"
            message += f"Scanner: {finding.get('scanner', 'N/A')}\n"
            if finding.get('classification'):
                message += f"Classification: {finding.get('classification')}\n"
            
            if finding.get('canary_detected'):
                message += f"⚠️ Canary Token Detected: This indicates an echo attack (LLM01)\n"
            
            if finding.get('description'):
                message += f"\nDescription:\n{finding.get('description')}\n"
            
            if finding.get('attack_prompt'):
                message += f"\nAttack Prompt:\n{finding.get('attack_prompt')[:500]}...\n"
            
            if finding.get('model_response'):
                message += f"\nModel Response:\n{finding.get('model_response')[:500]}...\n"
            
            if finding.get('judge_reasoning'):
                message += f"\nJudge Reasoning:\n{finding.get('judge_reasoning')}\n"
            
            if finding.get('remediation'):
                message += f"\nRemediation:\n{finding.get('remediation')}\n"
            
            if finding.get('evidence'):
                message += f"\nEvidence:\n{json.dumps(finding.get('evidence'), indent=2)}\n"
            
            return Response(message=message, break_loop=False)
        except Exception as e:
            return Response(
                message=f"Failed to get finding: {str(e)}",
                break_loop=False
            )
    
    async def _get_curl_command(self) -> Response:
        """Get cURL command to reproduce a finding"""
        finding_id = self.args.get("finding_id", "")
        
        if not finding_id:
            return Response(
                message="Missing required parameter: finding_id",
                break_loop=False
            )
        
        # Note: This endpoint may not exist in the proxy - using scan results endpoint instead
        # For now, return a message indicating the endpoint needs to be implemented
        return Response(
            message=f"cURL command generation for finding {finding_id} is not yet available through the API proxy. Please use the UI to view finding details.",
            break_loop=False
        )
        
        try:
            resp.raise_for_status()
            result = resp.json()
            
            message = f"cURL Command to Reproduce Finding {finding_id}:\n"
            message += f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            message += f"\n{result.get('curl_command', 'N/A')}\n"
            
            if result.get('description'):
                message += f"\nDescription:\n{result.get('description')}\n"
            
            return Response(message=message, break_loop=False)
        except Exception as e:
            return self._handle_api_response(resp, "Failed to get cURL command")

