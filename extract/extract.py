import zipfile
import requests
import pathlib

"""
Downloads and extracts the latest OpenPowerlifting bulk CSV.
Download
"""

SOURCE_URL = (
    "https://openpowerlifting.gitlab.io/opl-csv/files/"
    "openpowerlifting-latest.zip"
)
PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
ARCHIVE_PATH = RAW_DATA_DIR / "openpowerlifting-latest.zip"


def download_archive(url: str, output_path: pathlib.Path) -> pathlib.Path:
    """Download a remote archive and return its local path."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with requests.get(url, stream=True, timeout=60) as response:
        # checks whether http request is successful
        response.raise_for_status()

        with output_path.open("wb") as archive_file: 
        #wb = write binary mode overwrites the file if it already exists
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                # chunk size 1 MB 
                if chunk:
                    archive_file.write(chunk)

    return output_path


def extract_csv(
    zip_path: pathlib.Path,
    output_directory: pathlib.Path,
) -> pathlib.Path:
    """Extract the archive's single CSV file and return its local path."""
    output_directory.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(zip_path, "r") as zip_file:
        csv_files = [
            member
            for member in zip_file.infolist()
            if not member.is_dir()
            and pathlib.Path(member.filename).suffix.lower() == ".csv"
        ]

        if len(csv_files) != 1:
            raise ValueError(
                f"Expected exactly one CSV in {zip_path}, found {len(csv_files)}."
            )

        csv_path = pathlib.Path(zip_file.extract(csv_files[0], output_directory))

    return csv_path


def main() -> None:
    """Download and extract the latest OpenPowerlifting bulk CSV."""
    archive_path = download_archive(SOURCE_URL, ARCHIVE_PATH)
    csv_path = extract_csv(archive_path, RAW_DATA_DIR)
    print(f"Extracted CSV to {csv_path}")


if __name__ == "__main__":
    main()
