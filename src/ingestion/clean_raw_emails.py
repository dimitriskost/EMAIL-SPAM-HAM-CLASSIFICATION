
import os
from pathlib import Path
# Fix: Import SPAM_EMAILS_PATH and HAM_EMAILS_PATH from config instead of redefining paths at module import time
from src.config import RAW_FILES_PATH, SPAM_EMAILS_PATH, HAM_EMAILS_PATH


def file_check(root_dir):
    # Fix: Create output directories inside the function to avoid side effects on import
    SPAM_EMAILS_PATH.mkdir(parents=True, exist_ok=True)
    HAM_EMAILS_PATH.mkdir(parents=True, exist_ok=True)

    ose_files = []
    non_utf8 = []
    valid_files = []
    for root, dirs, files in os.walk(root_dir):
        folder_name = os.path.basename(root).lower()
        # Fix: Build a unique prefix from relative path so identical filenames across archives do not overwrite each other
        rel_prefix = str(Path(root).relative_to(root_dir)).replace(os.sep, "_")
        for file in files:
            # Fix: Skip SpamAssassin metadata 'cmds' files that are not emails
            if file == "cmds":
                continue
            path = os.path.join(root, file)
            if not os.path.isfile(path):
                continue
            try:
                with open(path, mode="r", encoding="utf-8") as f:
                    content = f.read()
            except OSError:
                ose_files.append(path)
                continue
            except UnicodeDecodeError:
                # Fix: Fall back to latin-1 decoding instead of dropping non-UTF8 emails (reduces selection bias against spam)
                non_utf8.append(path)
                try:
                    with open(path, mode="r", encoding="latin-1") as f:
                        content = f.read()
                except OSError:
                    ose_files.append(path)
                    continue

            valid_files.append(path)
            dest_name = f"{rel_prefix}_{file}"
            if "spam" in folder_name:
                dest_dir = SPAM_EMAILS_PATH
            elif "ham" in folder_name:
                dest_dir = HAM_EMAILS_PATH
            else:
                continue

            with open(dest_dir / dest_name, mode="w", encoding="utf-8") as out:
                out.write(content)
    return (valid_files, ose_files, non_utf8)


if __name__ == "__main__":
    valid_files, ose_files, non_utf8 = file_check(RAW_FILES_PATH)
    print(f"Valid: {len(valid_files)}")
    print(f"OS errors: {len(ose_files)}")
    print(f"Non-UTF8 (converted via latin-1): {len(non_utf8)}")

    if ose_files:
        print("\nFiles with OS errors:", ose_files)
    if non_utf8:
        print("\nNon-UTF8 files (first 10):", non_utf8[:10])
