#!/usr/bin/env python3
"""SQL EXPLAIN Analyzer

A tool that analyzes SQL query execution plans to detect performance issues,
estimate costs, and provide optimization recommendations.

Usage:
    python sql_analyzer.py
"""

import json
import sys
import os

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from analyzer import ExplainParser, RuleEngine, MockLLMAnalyzer


def analyze_file(filepath: str, output_format: str = "text"):
    """Analyze an EXPLAIN JSON file and print results."""
    parser = ExplainParser()
    
    try:
        explain_result = parser.parse_from_json_file(filepath)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in {filepath}: {e}")
        return None
    except Exception as e:
        print(f"Error: Failed to parse {filepath}: {e}")
        return None
    
    # Run analysis
    rule_engine = RuleEngine()
    analysis = rule_engine.analyze(explain_result)
    
    # Generate response
    llm = MockLLMAnalyzer()
    response = llm.analyze(analysis)
    
    if output_format == "json":
        print_json(response, analysis)
    else:
        print_text(response, analysis)
    
    return analysis


def print_text(response, analysis):
    """Print formatted text output."""
    print()
    print("=" * 60)
    print(f"  {response.verdict}")
    print("=" * 60)
    print()
    print(f"Summary: {response.summary}")
    print(f"Estimated Cost: {response.estimated_cost}")
    print()
    
    if analysis.issues:
        print("Issues Found:")
        print("-" * 60)
        for issue in analysis.issues:
            print(f"  [{issue.severity.value}] {issue.description}")
            print(f"           → {issue.recommendation}")
            print()
    else:
        print("No issues detected. Query is optimized.")
    print()


def print_json(response, analysis):
    """Print JSON output."""
    output = {
        "verdict": response.verdict,
        "summary": response.summary,
        "estimated_cost": response.estimated_cost,
        "issues": [
            {
                "severity": issue.severity.value,
                "rule": issue.rule_name,
                "description": issue.description,
                "recommendation": issue.recommendation
            }
            for issue in analysis.issues
        ],
        "metrics": {
            "bytes_scanned": analysis.bytes_scanned,
            "cost_usd": analysis.estimated_cost_usd
        }
    }
    print(json.dumps(output, indent=2))


def main():
    """Run analysis on example files."""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    examples_dir = os.path.join(script_dir, "examples")
    
    print()
    print("=" * 60)
    print("  SQL EXPLAIN Analyzer - Demo")
    print("=" * 60)
    
    # Example 1: Good query
    print("\n" + "=" * 60)
    print("  Example 1: Well-optimized query (with partition filter)")
    print("=" * 60)
    print("SQL: SELECT user_id, SUM(amount) FROM transactions")
    print("     WHERE date >= '2024-01-01' AND date < '2024-02-01'")
    print("     GROUP BY user_id")
    
    example1 = os.path.join(examples_dir, "example1_good_query.json")
    if os.path.exists(example1):
        analyze_file(example1)
    else:
        print(f"File not found: {example1}")
    
    # Example 2: Bad query
    print("\n" + "=" * 60)
    print("  Example 2: Problematic query (full table scan)")
    print("=" * 60)
    print("SQL: SELECT * FROM transactions WHERE user_id = 12345")
    
    example2 = os.path.join(examples_dir, "example2_bad_query.json")
    if os.path.exists(example2):
        analyze_file(example2)
    else:
        print(f"File not found: {example2}")
    
    # JSON output example
    print("\n" + "=" * 60)
    print("  JSON Output (for CI integration)")
    print("=" * 60)
    if os.path.exists(example2):
        analyze_file(example2, output_format="json")


if __name__ == "__main__":
    main()
