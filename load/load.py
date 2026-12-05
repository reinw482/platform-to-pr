"""Load the raw OpenPowerlifting CSV into DuckDB."""

import pathlib

import duckdb


PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
DATABASE_PATH = PROJECT_ROOT / "data" / "barbell.duckdb"


def load_csv(
    file_path: pathlib.Path,
    database_path: pathlib.Path = DATABASE_PATH,
) -> int:
    """Load a CSV into ``raw.opl_entries`` and return its row count.

    Args:
        file_path: The path to the CSV file.
        database_path: The path to the DuckDB database file.

    Returns:
        The number of rows loaded into ``raw.opl_entries``.

    Raises:
        FileNotFoundError: If the CSV file does not exist.
    """
    if not file_path.is_file():
        raise FileNotFoundError(f"CSV file not found: {file_path}")

    database_path.parent.mkdir(parents=True, exist_ok=True)

    with duckdb.connect(str(database_path)) as connection:
        connection.execute("CREATE SCHEMA IF NOT EXISTS raw")
        connection.execute(
            """
            CREATE OR REPLACE TABLE raw.opl_entries AS
            SELECT
                *,
                current_timestamp AS loaded_at
            FROM read_csv_auto(?)
            """,
            [str(file_path)],
        )
        row_count = connection.execute(
            "SELECT count(*) FROM raw.opl_entries"
        ).fetchone()[0]

    return row_count


def main() -> None:
    """Find the extracted CSV and load it into DuckDB."""
    csv_files = sorted(RAW_DATA_DIR.rglob("*.csv"))

    if len(csv_files) != 1:
        raise ValueError(
            f"Expected exactly one CSV in {RAW_DATA_DIR}, found {len(csv_files)}."
        )

    row_count = load_csv(csv_files[0])
    print(f"Loaded {row_count:,} rows into raw.opl_entries")


if __name__ == "__main__":
    main()