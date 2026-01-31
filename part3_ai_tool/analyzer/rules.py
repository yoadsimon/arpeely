"""Rule-based analysis engine for SQL EXPLAIN outputs."""

from dataclasses import dataclass
from enum import Enum
from typing import Callable, Optional

from .parser import ExplainResult


class Severity(Enum):
    """Issue severity levels."""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class Verdict(Enum):
    """Analysis verdict."""
    APPROVED = "APPROVED"
    NEEDS_REVIEW = "NEEDS_REVIEW"
    REJECTED = "REJECTED"


@dataclass
class Issue:
    """A detected issue in the query."""
    severity: Severity
    rule_name: str
    description: str
    recommendation: str


@dataclass
class AnalysisResult:
    """Complete analysis result."""
    verdict: Verdict
    issues: list
    summary: str
    bytes_scanned: int
    estimated_cost_usd: float
    
    @property
    def has_critical_issues(self) -> bool:
        return any(i.severity == Severity.CRITICAL for i in self.issues)
    
    @property
    def has_high_issues(self) -> bool:
        return any(i.severity == Severity.HIGH for i in self.issues)


class RuleEngine:
    """Engine that runs analysis rules against EXPLAIN results."""
    
    BYTES_THRESHOLD_HIGH = 100 * (1024 ** 3)   # 100 GB
    BYTES_THRESHOLD_CRITICAL = 1 * (1024 ** 4)  # 1 TB
    COST_THRESHOLD_HIGH = 0.50
    COST_THRESHOLD_CRITICAL = 5.00
    
    def __init__(self):
        self.rules = [
            self._check_full_table_scan,
            self._check_bytes_scanned,
            self._check_select_star,
            self._check_no_limit,
            self._check_cost_threshold,
        ]
    
    def analyze(self, explain_result: ExplainResult) -> AnalysisResult:
        """Run all rules and produce analysis result."""
        issues = []
        
        for rule in self.rules:
            issue = rule(explain_result)
            if issue:
                issues.append(issue)
        
        verdict = self._determine_verdict(issues)
        summary = self._generate_summary(explain_result, issues)
        
        return AnalysisResult(
            verdict=verdict,
            issues=issues,
            summary=summary,
            bytes_scanned=explain_result.bytes_scanned,
            estimated_cost_usd=explain_result.estimated_cost_usd
        )
    
    def _determine_verdict(self, issues: list) -> Verdict:
        """Determine verdict based on issue severities."""
        if any(i.severity == Severity.CRITICAL for i in issues):
            return Verdict.REJECTED
        if any(i.severity == Severity.HIGH for i in issues):
            return Verdict.NEEDS_REVIEW
        if any(i.severity == Severity.MEDIUM for i in issues):
            return Verdict.NEEDS_REVIEW
        return Verdict.APPROVED
    
    def _generate_summary(self, result: ExplainResult, issues: list) -> str:
        """Generate human-readable summary."""
        if not issues:
            return "Query is optimized. No performance issues detected."
        
        high_count = sum(1 for i in issues if i.severity in (Severity.HIGH, Severity.CRITICAL))
        
        if result.is_full_scan:
            return f"Query will scan {result.bytes_scanned_tb:.2f} TB without partition pruning. {high_count} high-severity issues found."
        
        return f"Found {len(issues)} issue(s), {high_count} high-severity. Review recommended."
    
    def _check_full_table_scan(self, result: ExplainResult) -> Optional[Issue]:
        """Check for full table scans (no partition filter)."""
        if result.is_full_scan:
            return Issue(
                severity=Severity.HIGH,
                rule_name="full_table_scan",
                description="Full table scan detected - no partition filter applied",
                recommendation="Add a filter on the partition column (e.g., WHERE date >= ...) to limit data scanned"
            )
        return None
    
    def _check_bytes_scanned(self, result: ExplainResult) -> Optional[Issue]:
        """Check if bytes scanned exceeds thresholds."""
        if result.bytes_scanned >= self.BYTES_THRESHOLD_CRITICAL:
            return Issue(
                severity=Severity.CRITICAL,
                rule_name="excessive_bytes_scanned",
                description=f"Query will scan {result.bytes_scanned_tb:.2f} TB of data",
                recommendation="Add filters to reduce data scanned. Consider partitioning or clustering."
            )
        elif result.bytes_scanned >= self.BYTES_THRESHOLD_HIGH:
            return Issue(
                severity=Severity.MEDIUM,
                rule_name="high_bytes_scanned",
                description=f"Query will scan {result.bytes_scanned_gb:.1f} GB of data",
                recommendation="Consider adding more specific filters to reduce scan size."
            )
        return None
    
    def _check_select_star(self, result: ExplainResult) -> Optional[Issue]:
        """Check for SELECT * usage."""
        if result.select_star:
            return Issue(
                severity=Severity.LOW,
                rule_name="select_star",
                description="SELECT * fetches all columns unnecessarily",
                recommendation="Select only the columns you need to reduce bytes scanned."
            )
        return None
    
    def _check_no_limit(self, result: ExplainResult) -> Optional[Issue]:
        """Check for queries without LIMIT clause."""
        if not result.has_limit and result.query_type == "SELECT":
            if result.bytes_scanned > 1 * (1024 ** 3):
                return Issue(
                    severity=Severity.LOW,
                    rule_name="no_limit_clause",
                    description="Query has no LIMIT clause - may return large result set",
                    recommendation="Add LIMIT clause if you don't need all rows."
                )
        return None
    
    def _check_cost_threshold(self, result: ExplainResult) -> Optional[Issue]:
        """Check if estimated cost exceeds thresholds."""
        if result.estimated_cost_usd >= self.COST_THRESHOLD_CRITICAL:
            return Issue(
                severity=Severity.HIGH,
                rule_name="high_cost",
                description=f"Estimated query cost: ${result.estimated_cost_usd:.2f}",
                recommendation="This query will be expensive. Optimize before running in production."
            )
        elif result.estimated_cost_usd >= self.COST_THRESHOLD_HIGH:
            return Issue(
                severity=Severity.MEDIUM,
                rule_name="moderate_cost",
                description=f"Estimated query cost: ${result.estimated_cost_usd:.2f}",
                recommendation="Consider optimizing to reduce costs."
            )
        return None
