
import requests
from src.config import LINKS, ZIPFILES_PATH
import os
from pathlib import Path


def download_zip_file(link: str, filename: str, dir: str | Path) -> None:
    # Fix: Convert dir to Path and create parent directories safely so str inputs and missing parents do not fail
    dir_path = Path(dir)
    dir_path.mkdir(parents=True, exist_ok=True)

    file = dir_path / filename

    try: 
        with requests.get(link, stream=True) as response:
            response.raise_for_status()
            with open(file, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
    except requests.exceptions.RequestException as e:
        print("Error downloading the file", e)


if __name__ == "__main__":
    for link, name in LINKS:
        download_zip_file(link, name, ZIPFILES_PATH)