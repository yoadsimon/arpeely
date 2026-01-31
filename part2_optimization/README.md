# Part 2: Query Optimization

## The Task

Refactor an inefficient PyPI downloads query that:
- Fails performance benchmarks
- Costs too much to run
- Is difficult to maintain

**Files:** `original_query.sql` (the problem) → `optimized_query.sql` (the solution)

## My Approach

1. Read through the query and identify anti-patterns
2. Explore the data to understand scale and verify issues
3. List each flaw with its impact
4. Refactor using CTEs to make logic clear
5. Fix each issue while maintaining equivalent results

### Data Exploration

Ran queries to understand the dataset scale:

| Metric | Value |
|--------|-------|
| Rows per day | ~500 million |
| Size per day | ~4 GB |
| January 2023 | ~125 GB |
| Distinct packages/day | ~310,000 |
| Full table | **Petabytes** |

This confirmed the severity of:
- **Date filter issue**: Bad filter scans entire table instead of 1 month
- **Correlated subqueries**: 310K packages × 3 = 930K table scans vs 2 with CTE

---

## Issues Found & Fixes

### 1. Date Filter Prevents Partition Pruning (Critical)

The PyPI table is partitioned by date. Converting to string disables partition pruning → full table scan.

**Before:**
```sql
WHERE CAST(a.timestamp AS STRING) LIKE '2023-01-%'
```

**After:**
```sql
WHERE timestamp >= '2023-01-01' AND timestamp < '2023-02-01'
```

**Impact:** ~100x improvement (scans 1 month vs entire table)

---

### 2. Correlated Subqueries (Critical)

Same subquery appears 3 times, each running once per row in outer query.

**Before:**
```sql
(SELECT COUNT(*) FROM `...file_downloads` internal
 WHERE internal.file.project = a.file.project
 AND internal.timestamp < '2023-01-01') AS historical_downloads
```

**After:**
```sql
-- CTE: Aggregate historical data once
WITH historical_downloads AS (
    SELECT file.project AS package_name, COUNT(*) AS download_count
    FROM `...file_downloads`
    WHERE timestamp < '2023-01-01'
    GROUP BY file.project
),
-- CTE: Aggregate Jan 2023 data
jan_2023_aggregated AS ( ... ),

-- CTE: Join instead of correlated subquery
with_metrics AS (
    SELECT j.*, h.download_count AS historical_downloads
    FROM jan_2023_aggregated j
    LEFT JOIN historical_downloads h ON j.package_name = h.package_name
)
```

**Impact:** ~3x improvement (1 scan vs N scans)

---

### 3. GROUP BY Computed Columns

Grouping by computed values forces recalculation.

**Before:**
```sql
GROUP BY package_name, version_string, cleaned_version_num,
         installer_type, environment_fingerprint, ...
```

**After:**
```sql
-- Group by base columns only
GROUP BY package_name, version_string, installer_name, 
         python_version, distro_name, distro_version, country_code
-- Compute derived columns AFTER grouping in a later CTE
```

---

### 4. Incorrect Country Code Filter

The filter excludes countries starting with 'Z': `'ZA' < 'Z'` is false (ZA, ZW, ZM excluded).

**Before:**
```sql
AND a.country_code > 'A' AND a.country_code < 'Z'
```

**After:**
```sql
AND country_code IS NOT NULL AND LENGTH(country_code) = 2
```

---

### 5. No Structure

Complex nested logic is hard to understand and maintain.

**Before:** One monolithic query with inline calculations

**After:** 5 clear CTEs with single responsibility:
```
1. historical_downloads  → Pre-2023 aggregates
2. jan_2023_raw         → Filtered raw data
3. jan_2023_aggregated  → Grouped metrics
4. with_metrics         → JOIN + derived columns
5. final                → Growth & rankings
```

---

## Summary

| Issue | Impact | Fix |
|-------|--------|-----|
| String date filter | Full table scan | Date range comparison |
| Correlated subqueries | N × table scans | CTE + JOIN |
| GROUP BY computed cols | Extra computation | Group base cols only |
| Bad country filter | Wrong results | Proper validation |
| No structure | Unmaintainable | 5 clear CTEs |
