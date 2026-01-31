"""Question 1: Aggregation & Filtering"""
import sys
sys.path.insert(0, '..')
from run_query import run_query

if __name__ == "__main__":
    run_query("query.sql", "results.csv")
