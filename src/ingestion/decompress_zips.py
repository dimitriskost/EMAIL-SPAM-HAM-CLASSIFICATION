
from src.config import RAW_FILES_PATH, ZIPFILES_PATH
from pathlib import Path
import os
import tarfile


# Fix: Remove unused bz2 imports, use context manager, extract safely with filter='data',
# and isolate each archive into its own subdirectory to prevent silent file overwriting
def extract_content(zip_dir, filename: str | Path, dest_path: Path | str):
    fullpath = Path(zip_dir) / filename
    archive_dir = Path(dest_path) / Path(filename).name.replace(".tar.bz2", "")
    archive_dir.mkdir(parents=True, exist_ok=True)
    with tarfile.open(fullpath) as file:
        file.extractall(archive_dir, filter="data")


if __name__ == "__main__":
    for file in os.listdir(ZIPFILES_PATH):
        extract_content(ZIPFILES_PATH, file, RAW_FILES_PATH)