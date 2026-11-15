import zipfile
import requests
import pathlib

"""
This script is used to extract data from the API and save it to a CSV file.
"""
def download_archive(url: str, output_path: pathlib.Path) -> pathlib.Path:
    """
    Download the archive from the URL and save it to the output path.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with requests.get(url, stream=True, timeout=60) as response:
        response.raise_for_status()

        with output_path.open("wb") as archive_file:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    archive_file.write(chunk)

    return output_path

