"""Parser for SQL EXPLAIN outputs from various databases."""

import json
import re
from dataclasses import dataclass
from typing import Optional


@dataclass
class ExplainResult:
    """Parsed EXPLAIN output with normalized metrics."""
    
    bytes_scanned: int
    estimated_cost_usd: float
    has_partition_filter: bool
    partition_column: Optional[str]
    is_full_scan: bool
    tables_accessed: list
    query_type: str  # SELECT, INSERT, UPDATE, DELETE
    has_limit: bool
    select_star: bool
    raw_plan: dict
    
    @property
    def bytes_scanned_gb(self) -> float:
        return self.bytes_scanned / (1024 ** 3)
    
    @property
    def bytes_scanned_tb(self) -> float:
        return self.bytes_scanned / (1024 ** 4)


class ExplainParser:
    """Parse EXPLAIN outputs from BigQuery (and extensible to other DBs)."""
    
    # BigQuery pricing: $5 per TB scanned
    BIGQUERY_PRICE_PER_TB = 5.0
    
    def parse_bigquery_dry_run(self, dry_run_result: dict) -> ExplainResult:
        """Parse BigQuery dry-run job statistics."""
        stats = dry_run_result.get("statistics", {})
        query_stats = stats.get("query", {})
        
        bytes_scanned = int(dry_run_result.get("totalBytesProcessed", 0))
        
        tables = []
        for table_ref in query_stats.get("referencedTables", []):
            table_name = f"{table_ref.get('datasetId', '')}.{table_ref.get('tableId', '')}"
            tables.append(table_name)
        
        has_partition_filter = False
        partition_column = None
        query_plan = query_stats.get("queryPlan", [])
        
        for stage in query_plan:
            for step in stage.get("steps", []):
                substeps = step.get("substeps", [])
                for substep in substeps:
                    if "partition" in substep.lower() and "filter" in substep.lower():
                        has_partition_filter = True
                    if "_PARTITIONTIME" in substep or "_PARTITIONDATE" in substep:
                        partition_column = "_PARTITIONTIME"
                        has_partition_filter = True
        
        bytes_tb = bytes_scanned / (1024 ** 4)
        estimated_cost = bytes_tb * self.BIGQUERY_PRICE_PER_TB
        
        return ExplainResult(
            bytes_scanned=bytes_scanned,
            estimated_cost_usd=estimated_cost,
            has_partition_filter=has_partition_filter,
            partition_column=partition_column,
            is_full_scan=not has_partition_filter and bytes_scanned > 10 * (1024 ** 3),
            tables_accessed=tables,
            query_type="SELECT",
            has_limit=False,
            select_star=False,
            raw_plan=dry_run_result
        )
    
    def parse_from_json_file(self, filepath: str) -> ExplainResult:
        """Load and parse EXPLAIN from JSON file."""
        with open(filepath, "r") as f:
            data = json.load(f)
        return self.parse_bigquery_dry_run(data)
    
    def parse_sql_for_patterns(self, sql: str, result: ExplainResult) -> ExplainResult:
        """Analyze SQL text for additional patterns."""
        sql_upper = sql.upper()
        result.select_star = bool(re.search(r"SELECT\s+\*", sql_upper))
        result.has_limit = "LIMIT" in sql_upper
        
        if sql_upper.strip().startswith("SELECT"):
            result.query_type = "SELECT"
        elif sql_upper.strip().startswith("INSERT"):
            result.query_type = "INSERT"
        elif sql_upper.strip().startswith("UPDATE"):
            result.query_type = "UPDATE"
        elif sql_upper.strip().startswith("DELETE"):
            result.query_type = "DELETE"
        
        return result
    
    def create_mock_result(
        self,
        bytes_scanned: int,
        has_partition_filter: bool = False,
        tables: list = None,
        select_star: bool = False,
        has_limit: bool = False
    ) -> ExplainResult:
        """Create a mock ExplainResult for testing/demo purposes."""
        bytes_tb = bytes_scanned / (1024 ** 4)
        
        return ExplainResult(
            bytes_scanned=bytes_scanned,
            estimated_cost_usd=bytes_tb * self.BIGQUERY_PRICE_PER_TB,
            has_partition_filter=has_partition_filter,
            partition_column="date" if has_partition_filter else None,
            is_full_scan=not has_partition_filter and bytes_scanned > 10 * (1024 ** 3),
            tables_accessed=tables or ["unknown_table"],
            query_type="SELECT",
            has_limit=has_limit,
            select_star=select_star,
            raw_plan={}
        )
