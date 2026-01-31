"""Mock LLM analyzer that simulates AI-generated analysis responses."""

from dataclasses import dataclass
from .rules import AnalysisResult, Severity, Verdict


@dataclass
class LLMResponse:
    """Simulated LLM response for MR comment."""
    verdict: str
    summary: str
    detailed_analysis: str
    recommendations: list
    estimated_cost: str
    confidence: str
    
    def to_markdown(self) -> str:
        """Format as markdown for MR comment."""
        emoji = {
            "APPROVED": "✅",
            "NEEDS_REVIEW": "⚠️",
            "REJECTED": "❌"
        }.get(self.verdict, "❓")
        
        md = f"## {emoji} SQL Analysis: {self.verdict}\n\n"
        md += f"**Summary:** {self.summary}\n\n"
        md += f"**Estimated Cost:** {self.estimated_cost}\n\n"
        
        if self.recommendations:
            md += "### Recommendations\n\n"
            for rec in self.recommendations:
                md += f"- {rec}\n"
            md += "\n"
        
        md += f"### Detailed Analysis\n\n{self.detailed_analysis}\n\n"
        md += f"---\n*Analysis confidence: {self.confidence}*"
        
        return md
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON output."""
        return {
            "verdict": self.verdict,
            "summary": self.summary,
            "detailed_analysis": self.detailed_analysis,
            "recommendations": self.recommendations,
            "estimated_cost": self.estimated_cost,
            "confidence": self.confidence
        }


class MockLLMAnalyzer:
    """Simulates LLM-style analysis responses."""
    
    TEMPLATES = {
        "approved_optimal": {
            "summary": "Query is well-optimized and follows BigQuery best practices.",
            "detail": "The query efficiently uses partition pruning to minimize data scanned. Cost is within acceptable limits for production workloads.",
            "confidence": "HIGH"
        },
        "approved_minor": {
            "summary": "Query is acceptable with minor optimization opportunities.",
            "detail": "The query will execute efficiently. Some minor improvements could be made but are not blocking for production deployment.",
            "confidence": "HIGH"
        },
        "needs_review_scan": {
            "summary": "Query performs a full table scan - significant cost implications.",
            "detail": "Without partition filtering, this query will scan the entire table on every execution. In BigQuery, you pay for bytes scanned, making this query expensive to run repeatedly.",
            "confidence": "HIGH"
        },
        "needs_review_cost": {
            "summary": "Query cost exceeds recommended thresholds.",
            "detail": "While the query may be functionally correct, the estimated cost suggests it could become expensive at scale.",
            "confidence": "MEDIUM"
        },
        "rejected_critical": {
            "summary": "Query has critical performance issues - do not deploy.",
            "detail": "This query would scan an excessive amount of data, resulting in high costs and potential timeout issues. The query must be optimized before deployment.",
            "confidence": "HIGH"
        }
    }
    
    def analyze(self, rule_result: AnalysisResult, sql: str = None) -> LLMResponse:
        """Generate LLM-style analysis from rule engine results."""
        template = self._select_template(rule_result)
        
        recommendations = [
            f"[{issue.severity.value}] {issue.recommendation}"
            for issue in rule_result.issues
        ]
        
        detailed = self._generate_detailed_analysis(rule_result, template)
        
        cost_str = f"${rule_result.estimated_cost_usd:.2f}"
        bytes_str = self._format_bytes(rule_result.bytes_scanned)
        estimated_cost = f"{cost_str} ({bytes_str} scanned)"
        
        return LLMResponse(
            verdict=rule_result.verdict.value,
            summary=template["summary"],
            detailed_analysis=detailed,
            recommendations=recommendations,
            estimated_cost=estimated_cost,
            confidence=template["confidence"]
        )
    
    def _select_template(self, result: AnalysisResult) -> dict:
        """Select appropriate response template based on analysis."""
        if result.verdict == Verdict.REJECTED:
            return self.TEMPLATES["rejected_critical"]
        
        if result.verdict == Verdict.NEEDS_REVIEW:
            scan_issue = any(
                i.rule_name in ("full_table_scan", "excessive_bytes_scanned")
                for i in result.issues
            )
            if scan_issue:
                return self.TEMPLATES["needs_review_scan"]
            return self.TEMPLATES["needs_review_cost"]
        
        if result.issues:
            return self.TEMPLATES["approved_minor"]
        return self.TEMPLATES["approved_optimal"]
    
    def _generate_detailed_analysis(self, result: AnalysisResult, template: dict) -> str:
        """Generate detailed analysis text."""
        lines = [template["detail"], ""]
        lines.append("**Metrics:**")
        lines.append(f"- Bytes to scan: {self._format_bytes(result.bytes_scanned)}")
        lines.append(f"- Estimated cost: ${result.estimated_cost_usd:.2f}")
        lines.append(f"- Issues found: {len(result.issues)}")
        
        if result.issues:
            lines.append("")
            lines.append("**Issues Detected:**")
            for issue in result.issues:
                lines.append(f"- **[{issue.severity.value}]** {issue.description}")
        
        return "\n".join(lines)
    
    def _format_bytes(self, bytes_val: int) -> str:
        """Format bytes in human-readable form."""
        if bytes_val >= 1024 ** 4:
            return f"{bytes_val / (1024 ** 4):.2f} TB"
        elif bytes_val >= 1024 ** 3:
            return f"{bytes_val / (1024 ** 3):.1f} GB"
        elif bytes_val >= 1024 ** 2:
            return f"{bytes_val / (1024 ** 2):.1f} MB"
        else:
            return f"{bytes_val / 1024:.1f} KB"
