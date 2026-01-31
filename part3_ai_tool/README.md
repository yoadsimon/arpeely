# SQL EXPLAIN Analyzer

Automated SQL performance analysis for CI/CD pipelines.

## Problem Statement

**Context:** In my company, both engineers and analysts use dbt to write data models. My team is responsible for the data warehouse and approves all model changes through merge requests.

**The Challenge:** 
- We can't always spot production problems just by reading the SQL
- A query might look fine but do a full table scan in production
- Bad queries lock tables, causing our pipelines to fail
- Manual code review doesn't scale and misses edge cases

**Note:** The production system uses Redshift. This demo uses BigQuery for the assessment, though the approach applies to any data warehouse.

**The Solution:**
I built a CI integration that runs `EXPLAIN` on changed models against production data. The execution plan is analyzed (originally sent to an LLM, here simulated with rules) and posts feedback as an MR comment with approve/reject verdict.

**Impact:** This system is currently in production at my company, catching expensive queries before they impact our pipelines.

**See `screenshots/` for actual production examples.**

## Quick Start

```bash
cd part3_ai_tool
python sql_analyzer.py
```

No dependencies required - runs with standard Python 3.

## What It Checks

| Rule | Severity | Description |
|------|----------|-------------|
| Full table scan | HIGH | No partition filter |
| Excessive bytes | CRITICAL | Scans > 1TB |
| High cost | HIGH | Estimated cost > $5 |
| SELECT * | LOW | Fetches all columns |
| No LIMIT | LOW | Unbounded result set |

## Example Output

```
Example 1: Well-optimized query
APPROVED - $0.01 (1.2 GB scanned)

Example 2: Problematic query  
REJECTED - $11.50 (2.30 TB scanned)
Issues: Full table scan, excessive data
```

## File Structure

```
part3_ai_tool/
├── sql_analyzer.py     # Main script
├── analyzer/           # Analysis modules
├── examples/           # Sample inputs
└── screenshots/        # Real production examples
```
