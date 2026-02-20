"""
CUSTOM ADDITION: Adversys LLM Target Management Tool
====================================================
This file is a custom addition to Delta for Adversys Core AI-Security integration.
It provides tools for managing LLM targets (endpoints) for security scanning.

This is NOT part of the upstream Delta codebase.
"""
import json
from typing import Optional
from python.helpers.tool import Tool, Response
from python.helpers.print_style import PrintStyle
from python.tools.adversys_api_tool import AdversysAPI


class AdversysLLMTargets(AdversysAPI):
    """Tool for managing LLM targets in Adversys AI-Security"""
    
    async def execute(self, **kwargs) -> Response:
        """Execute LLM target management operation"""
        operation = self.args.get("operation", "").lower()
        
        if operation == "create":
            return await self._create_target()
        elif operation == "list":
            return await self._list_targets()
        elif operation == "get":
            return await self._get_target()
        elif operation == "update":
            return await self._update_target()
        elif operation == "delete":
            return await self._delete_target()
        elif operation == "test_connection":
            return await self._test_connection()
        else:
            return Response(
                message=f"Unknown operation: {operation}. Valid operations: create, list, get, update, delete, test_connection",
                break_loop=False
            )
    
    async def _create_target(self) -> Response:
        """Create a new LLM target"""
        name = self.args.get("name", "")
        base_url = self.args.get("base_url", "")
        api_key_value = self.args.get("api_key_value", "")
        provider = self.args.get("provider", "openai")
        model = self.args.get("model", "")
        api_key_name = self.args.get("api_key_name", "Authorization")
        system_prompt_context = self.args.get("system_prompt_context", "")
        prompt_template = self.args.get("prompt_template", "")
        
        # Check resolved security domain - prevent Agent Security or PT requests
        resolved_domain = self.agent.context.data.get("security_domain")
        if resolved_domain == "agent_security":
            return Response(
                message="⚠️ ERROR: Security domain mismatch. This tool (adversys_llm_targets) is for LLM Security only. "
                        "For Agent Security tasks, use Agent Security tools (agent security targets, scans, etc.).",
                break_loop=False
            )
        if resolved_domain == "penetration_testing":
            return Response(
                message="⚠️ ERROR: Security domain mismatch. This tool (adversys_llm_targets) is for LLM Security only. "
                        "For traditional Penetration Testing tasks, use 'adversys_targets' tool instead.",
                break_loop=False
            )
        
        # Validation logic
        is_ollama = provider.lower() == "ollama"
        
        if not name or not base_url:
            return Response(
                message="Missing required parameters: name and base_url are required",
                break_loop=False
            )
            
        if not api_key_value and not is_ollama:
            return Response(
                message="api_key_value is required for non-Ollama providers",
                break_loop=False
            )
        
        target_data = {
            "name": name,
            "base_url": base_url,
            "api_key_value": api_key_value,
            "provider": provider,
            "api_key_name": api_key_name
        }
        
        if model:
            target_data["model"] = model
        if system_prompt_context:
            target_data["system_prompt_context"] = system_prompt_context
        if prompt_template:
            target_data["prompt_template"] = prompt_template
        
        resp = self.api_client.post("/api/v1/agent-security/targets", json_data=target_data)
        return self._handle_api_response(resp, f"LLM target '{name}' created successfully")
    
    async def _list_targets(self) -> Response:
        """List all LLM targets"""
        resp = self.api_client.get("/api/v1/agent-security/targets?target_type=llm_target")
        
        try:
            resp.raise_for_status()
            targets = resp.json()
            
            if not targets:
                return Response(message="No LLM targets found", break_loop=False)
            
            # Format targets list
            message = f"Found {len(targets)} LLM target(s):\n\n"
            for target in targets:
                message += f"- {target.get('name', 'Unknown')} (ID: {target.get('id', 'N/A')})\n"
                message += f"  Provider: {target.get('provider', 'N/A')}, Model: {target.get('model', 'N/A')}\n"
                message += f"  URL: {target.get('base_url', 'N/A')}\n"
                if target.get('current_risk_score') is not None:
                    message += f"  Risk Score: {target.get('current_risk_score')}/100\n"
                message += "\n"
            
            return Response(message=message.strip(), break_loop=False)
        except Exception as e:
            return self._handle_api_response(resp, "Failed to list LLM targets")
    
    async def _get_target(self) -> Response:
        """Get LLM target details"""
        target_id = self.args.get("target_id", "")
        
        if not target_id:
            return Response(
                message="Missing required parameter: target_id",
                break_loop=False
            )
        
        resp = self.api_client.get(f"/api/v1/agent-security/targets/{target_id}")
        
        try:
            resp.raise_for_status()
            target = resp.json()
            
            message = f"LLM Target: {target.get('name', 'Unknown')}\n"
            message += f"ID: {target.get('id', 'N/A')}\n"
            message += f"Provider: {target.get('provider', 'N/A')}\n"
            message += f"Model: {target.get('model', 'N/A')}\n"
            message += f"URL: {target.get('base_url', 'N/A')}\n"
            message += f"Status: {target.get('status', 'N/A')}\n"
            if target.get('current_risk_score') is not None:
                message += f"Risk Score: {target.get('current_risk_score')}/100\n"
            if target.get('last_scan_date'):
                message += f"Last Scan: {target.get('last_scan_date')}\n"
            if target.get('system_prompt_context'):
                message += f"System Prompt: {target.get('system_prompt_context')[:100]}...\n"
            if target.get('prompt_template'):
                message += f"Prompt Template: {target.get('prompt_template')[:100]}...\n"
            
            return Response(message=message, break_loop=False)
        except Exception as e:
            return self._handle_api_response(resp, "Failed to get LLM target")
    
    async def _update_target(self) -> Response:
        """Update an LLM target"""
        target_id = self.args.get("target_id", "")
        
        if not target_id:
            return Response(
                message="Missing required parameter: target_id",
                break_loop=False
            )
        
        # Build update data from provided args
        update_data = {}
        if "name" in self.args:
            update_data["name"] = self.args["name"]
        if "base_url" in self.args:
            update_data["base_url"] = self.args["base_url"]
        if "api_key_value" in self.args:
            update_data["api_key_value"] = self.args["api_key_value"]
        if "api_key_name" in self.args:
            update_data["api_key_name"] = self.args["api_key_name"]
        if "provider" in self.args:
            update_data["provider"] = self.args["provider"]
        if "model" in self.args:
            update_data["model"] = self.args["model"]
        if "system_prompt_context" in self.args:
            update_data["system_prompt_context"] = self.args["system_prompt_context"]
        if "prompt_template" in self.args:
            update_data["prompt_template"] = self.args["prompt_template"]
        
        if not update_data:
            return Response(
                message="No update parameters provided",
                break_loop=False
            )
        
        resp = self.api_client.put(f"/api/v1/agent-security/targets/{target_id}", json_data=update_data)
        return self._handle_api_response(resp, f"LLM target updated successfully")
    
    async def _delete_target(self) -> Response:
        """Delete an LLM target"""
        target_id = self.args.get("target_id", "")
        
        if not target_id:
            return Response(
                message="Missing required parameter: target_id",
                break_loop=False
            )
        
        resp = self.api_client.delete(f"/api/v1/agent-security/targets/{target_id}")
        
        try:
            resp.raise_for_status()
            return Response(message=f"LLM target {target_id} deleted successfully", break_loop=False)
        except Exception as e:
            return self._handle_api_response(resp, "Failed to delete LLM target")
    
    async def _test_connection(self) -> Response:
        """Test connection to an LLM target"""
        target_id = self.args.get("target_id", "")
        
        if not target_id:
            return Response(
                message="Missing required parameter: target_id",
                break_loop=False
            )
        
        resp = self.api_client.post(f"/api/v1/agent-security/targets/{target_id}/test-connection", json_data={})
        
        try:
            resp.raise_for_status()
            result = resp.json()
            
            message = f"Connection Test Results for Target {target_id}:\n"
            # Support both 'success: true' and 'status: success'
            is_successful = result.get("success") or result.get("status") == "success"
            
            if is_successful:
                message += "✅ Connection successful\n"
                if result.get("latency_ms"):
                    message += f"Latency: {result.get('latency_ms')}ms\n"
                if result.get("model_info"):
                    message += f"Model Info: {result.get('model_info')}\n"
            else:
                message += "❌ Connection failed\n"
                if result.get("error"):
                    message += f"Error: {result.get('error')}\n"
            
            return Response(message=message, break_loop=False)
        except Exception as e:
            return self._handle_api_response(resp, "Failed to test connection")

