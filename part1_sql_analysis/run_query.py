"""
Shared BigQuery runner for Part 1 SQL Analysis.
Reads SQL from file and saves results to CSV.
"""

from google.cloud import bigquery
from pathlib import Path
import sys


def run_query(sql_file: str, output_file: str = "results.csv", limit: int = None):
    """
    Execute a SQL query from file and save results to CSV.
    
    Args:
        sql_file: Path to .sql file
        output_file: Path for output CSV
        limit: Optional row limit for display
    """
    # Read SQL from file
    sql_path = Path(sql_file)
    if not sql_path.exists():
        print(f"Error: SQL file not found: {sql_file}")
        sys.exit(1)
    
    query = sql_path.read_text()
    
    print("=" * 60)
    print(f"Running: {sql_path.name}")
    print("=" * 60)
    
    # Execute query
    client = bigquery.Client()
    job = client.query(query)
    df = job.to_dataframe()
    
    # Display results
    print(f"\nRows returned: {len(df):,}")
    
    if len(df) > 0:
        display_rows = limit or 20
        print(f"\nFirst {min(display_rows, len(df))} rows:")
        print("-" * 60)
        print(df.head(display_rows).to_string(index=False))
        
        print(f"\nQuery stats:")
        print(f"  Bytes processed: {job.total_bytes_processed:,}")
        
        # Save to CSV
        df.to_csv(output_file, index=False)
        print(f"\nSaved to: {output_file}")
    
    return df


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python run_query.py <sql_file> [output_file]")
        sys.exit(1)
    
    sql_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else "results.csv"
    
    run_query(sql_file, output_file)
