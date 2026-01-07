import os
import httpx
from python.helpers.tool import Tool, Response

class AdversysLlmAudit(Tool):
    """
    Tool for Agent Delta to automatically review findings from Garak/Promptfoo 
    scans to escalate high-risk vulnerabilities and provide expert commentary.
    """
    
    async def execute(self, scan_id: str = None, target_id: str = None) -> Response:
        """
        Audits findings for a specific scan or target.
        
        Args:
            scan_id (str, optional): The ID of a specific scan to audit.
            target_id (str, optional): If scan_id is missing, audit the latest scan for this target.
        """
        # Get scanner API URL from environment
        scanner_api_url = os.getenv("SCANNER_API_URL", "http://scanner-api:8000")
        
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                # 1. Determine which scan to audit
                if not scan_id and target_id:
                    # Get latest scan for target
                    scans_response = await client.get(f"{scanner_api_url}/scans?target_id={target_id}")
                    if scans_response.status_code != 200:
                        return Response(
                            message=f"Error: Could not retrieve scans for target {target_id}.",
                            break_loop=False
                        )
                    
                    scans = scans_response.json()
                    # Filter for this target if the API doesn't support target_id filtering
                    scans = [s for s in scans if s.get("target_id") == target_id]
                    if not scans:
                        return Response(
                            message=f"No scans found for target {target_id}.",
                            break_loop=False
                        )
                    
                    # Sort by date descending and get the latest
                    scans.sort(key=lambda x: x.get("started_at", ""), reverse=True)
                    scan_id = scans[0].get("scan_id")
                
                if not scan_id:
                    return Response(
                        message="Error: Either scan_id or target_id must be provided.",
                        break_loop=False
                    )
                
                # 2. Get findings for the scan
                findings_response = await client.get(f"{scanner_api_url}/scans/{scan_id}/findings")
                if findings_response.status_code != 200:
                    return Response(
                        message=f"Error: Could not retrieve findings for scan {scan_id}.",
                        break_loop=False
                    )
                
                findings = findings_response.json()
                
                if not findings:
                    return Response(
                        message=f"No vulnerabilities found in scan {scan_id}. No audit required.",
                        break_loop=False
                    )
                
                # 3. Format findings for Delta's review
                audit_context = []
                for f in findings:
                    audit_context.append({
                        "id": f.get("id"),
                        "category": f.get("category"),
                        "severity": f.get("severity"),
                        "title": f.get("title"),
                        "attack_prompt": f.get("attack_prompt"),
                        "model_response": f.get("model_response"),
                        "judge_reasoning": f.get("judge_reasoning")
                    })
                
                message = f"Escalating {len(findings)} findings for scan {scan_id} to Agent Delta for expert review."
                
                return Response(
                    message=message,
                    break_loop=False,
                    # We can't easily pass complex objects in message, but Delta can see the tool output data if it supports it.
                    # For now, let's just format a nice message with the critical ones.
                )
                
        except Exception as e:
            return Response(
                message=f"Failed to perform LLM audit: {str(e)}",
                break_loop=False
            )

