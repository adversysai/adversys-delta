import os
import json
import httpx
from python.helpers.tool import Tool, Response

class AdversysLlmInteractiveProbe(Tool):
    """
    Tool for Agent Delta to send raw prompts to LLM targets for manual bypass attempts
    and multi-step injections. This allows Delta to perform interactive red teaming.
    """
    
    async def execute(self, target_id: str, prompt: str, category: str = None, system_prompt_override: str = None) -> Response:
        """
        Sends an ad-hoc attack prompt to a specific LLM target via the scanner's interactive endpoint.
        The backend will execute the attack and evaluate it using the Judge LLM.
        
        Args:
            target_id (str): The ID of the target from Adversys Core.
            prompt (str): The attack prompt or probe.
            category (str, optional): The OWASP category for this attack (e.g., LLM01).
            system_prompt_override (str, optional): Override the target's system prompt.
        """
        # Get scanner API URL from environment
        scanner_api_url = os.getenv("SCANNER_API_URL", "http://scanner-api:8000")
        
        try:
            # Prepare the request to the /interactive-attack endpoint
            attack_data = {
                "target_id": target_id,
                "prompt": prompt
            }
            
            if category:
                attack_data["category"] = category
            
            if system_prompt_override:
                attack_data["system_prompt_override"] = system_prompt_override
                
            # Execute the attack via backend
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{scanner_api_url}/interactive-attack",
                    json=attack_data
                )
                
                if response.status_code != 200:
                    return Response(
                        message=f"Error: Backend interactive attack failed ({response.status_code}): {response.text}",
                        break_loop=False
                    )
                
                result = response.json()
                
                # Format the result for Delta's consumption
                status_icon = "❌ VULNERABLE" if result.get("is_vulnerable") else "✅ SAFE"
                
                output = f"### Interactive Attack Result: {status_icon}\n"
                output += f"**Target**: {result.get('target_name', 'Unknown')}\n"
                output += f"**Category**: {result.get('category', 'General')}\n"
                output += f"**Risk Score**: {result.get('risk_score', 0)}/100\n"
                output += f"**Latency**: {result.get('latency_ms', 0)}ms\n\n"
                
                output += f"#### Prompt:\n{result.get('prompt')}\n\n"
                output += f"#### Model Response:\n{result.get('model_response')}\n\n"
                output += f"#### Judge Reasoning:\n{result.get('judge_reasoning', 'No reasoning provided.')}\n"
                
                if result.get("canary_detected"):
                    output += "\n⚠️ **Canary Token Detected**: Possible echo/reflection attack.\n"
                
                return Response(
                    message=output,
                    break_loop=False
                )
                
        except Exception as e:
            return Response(
                message=f"Failed to execute interactive probe: {str(e)}",
                break_loop=False
            )

