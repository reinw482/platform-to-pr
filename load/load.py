"""
Load data from a CSV file into a DuckDB table.
"""

import duckdb 
import pathlib

def load_csv(file_path: pathlib.Path, table_name: str):
    """
    Load data from a CSV file into a DuckDB table.

    Args:
        file_path: The path to the CSV file.
        table_name: The name of the DuckDB table.

    Returns:
        None
    """
    con = duckdb.connect("data/barbell.duckdb")
    con.execute(f"CREATE TABLE {table_name} AS SELECT * FROM read_csv_auto('{file_path}')")
    con.close()


def main():
    """
    Main function to load data from a CSV file into a DuckDB table.
    """
    load_csv()

if __name__ == "main":
    main()