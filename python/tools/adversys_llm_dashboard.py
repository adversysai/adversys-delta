"""
CUSTOM ADDITION: Adversys LLM Dashboard Tool
============================================
This file is a custom addition to Delta for Adversys Core AI-Security integration.
It provides tools for retrieving high-level security overview and statistics.

This is NOT part of the upstream Delta codebase.
"""
import json
from typing import Optional
from python.helpers.tool import Tool, Response
from python.helpers.print_style import PrintStyle
from python.tools.adversys_api_tool import AdversysAPI


class AdversysLLMDashboard(AdversysAPI):
    """Tool for retrieving LLM security dashboard data in Adversys AI-Security"""
    
    async def execute(self, **kwargs) -> Response:
        """Execute dashboard operation"""
        operation = self.args.get("operation", "").lower()
        
        if operation == "get_summary" or operation == "summary" or not operation:
            return await self._get_summary()
        else:
            return Response(
                message=f"Unknown operation: {operation}. Valid operations: get_summary (or summary)",
                break_loop=False
            )
    
    async def _get_summary(self) -> Response:
        """Get high-level security overview and statistics"""
        # Dashboard endpoint not yet available in API proxy
        # Return a message indicating this needs to be implemented
        return Response(
            message="Dashboard endpoint is not yet available through the API proxy. Please use the UI to view the dashboard.",
            break_loop=False
        )
        
        try:
            resp.raise_for_status()
            data = resp.json()
            
            message = "📊 LLM Security Dashboard Summary\n"
            message += "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            
            # Global Risk Score
            risk_score = data.get("global_risk_score", 0)
            risk_level = "CRITICAL" if risk_score >= 70 else "HIGH" if risk_score >= 40 else "MEDIUM" if risk_score >= 20 else "LOW"
            risk_emoji = "🔴" if risk_score >= 70 else "🟠" if risk_score >= 40 else "🟡" if risk_score >= 20 else "🟢"
            
            message += f"{risk_emoji} Global Risk Score: {risk_score}/100 ({risk_level})\n\n"
            
            # Targets Overview
            message += "🎯 Targets:\n"
            message += f"  Total: {data.get('total_targets', 0)}\n"
            message += f"  Active: {data.get('active_targets', 0)}\n\n"
            
            # Scans Overview
            message += "🔍 Scans:\n"
            message += f"  Total: {data.get('total_scans', 0)}\n\n"
            
            # Findings Overview
            message += "⚠️ Findings:\n"
            message += f"  Total: {data.get('total_findings', 0)}\n"
            message += f"  🔴 Critical: {data.get('critical_findings', 0)}\n"
            message += f"  🟠 High: {data.get('high_findings', 0)}\n"
            message += f"  🟡 Medium: {data.get('medium_findings', 0)}\n"
            message += f"  🟢 Low: {data.get('low_findings', 0)}\n\n"
            
            # Risk Trend (if available)
            trend = data.get("trend", [])
            if trend and len(trend) > 0:
                message += "📈 Risk Trend (Last 7 Days):\n"
                for day in trend[-7:]:  # Last 7 days
                    date = day.get("date", "N/A")
                    score = day.get("score", 0)
                    message += f"  {date}: {score}/100\n"
                message += "\n"
            
            # Targets List (if available)
            targets_list = data.get("targets_list", [])
            if targets_list:
                message += "🎯 Target Details:\n"
                for target in targets_list[:10]:  # Limit to first 10
                    name = target.get("name", "Unknown")
                    risk = target.get("risk_score", 0)
                    findings = target.get("findings_count", 0)
                    message += f"  • {name}: Risk {risk}/100, {findings} findings\n"
                if len(targets_list) > 10:
                    message += f"  ... and {len(targets_list) - 10} more targets\n"
                message += "\n"
            
            # Heatmap (if available)
            heatmap = data.get("heatmap", {})
            if heatmap:
                message += "🔥 Category Heatmap:\n"
                # Sort by count descending
                sorted_categories = sorted(heatmap.items(), key=lambda x: x[1], reverse=True)
                for category, count in sorted_categories[:10]:  # Top 10
                    message += f"  {category}: {count} findings\n"
                message += "\n"
            
            # Recommendations
            if risk_score >= 70:
                message += "💡 Recommendation: Immediate remediation required. Critical vulnerabilities detected.\n"
            elif risk_score >= 40:
                message += "💡 Recommendation: Review and remediation recommended before production deployment.\n"
            elif risk_score >= 20:
                message += "💡 Recommendation: Model shows low risk. Monitor and address medium/low findings.\n"
            else:
                message += "💡 Recommendation: Model appears secure. Continue monitoring.\n"
            
            return Response(message=message, break_loop=False)
        except Exception as e:
            return self._handle_api_response(resp, "Failed to get dashboard summary")

