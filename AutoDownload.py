from pathlib import Path
import shutil


DOWNLOADS_FOLDER = Path(r"D:\Downloads")
FILE_CATEGORIES = {
    "images": {".jpg", ".jpeg"},
    "data": {".csv", ".xlsx"},
    "docs": {".txt", ".doc", ".pdf"},
    "archive": {".zip"},
}


def organize_downloads():
    if not DOWNLOADS_FOLDER.is_dir():
        raise FileNotFoundError(f"Downloads folder does not exist: {DOWNLOADS_FOLDER}")

    destinations = {
        extension: DOWNLOADS_FOLDER / folder_name
        for folder_name, extensions in FILE_CATEGORIES.items()
        for extension in extensions
    }

    for folder_name in FILE_CATEGORIES:
        (DOWNLOADS_FOLDER / folder_name).mkdir(exist_ok=True)

    for file_path in DOWNLOADS_FOLDER.iterdir():
        if not file_path.is_file():
            continue

        destination_folder = destinations.get(file_path.suffix.lower())
        if destination_folder is None:
            continue

        destination_path = destination_folder / file_path.name
        if destination_path.exists():
            raise FileExistsError(f"Destination file already exists: {destination_path}")

        shutil.move(str(file_path), str(destination_path))
        print(f"Moved: {file_path.name} -> {destination_folder.name}")


if __name__ == "__main__":
    organize_downloads()
