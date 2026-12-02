import argparse
import shutil
from pathlib import Path


PHOTO_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".gif",
    ".bmp",
    ".tif",
    ".tiff",
    ".webp",
    ".heic",
}


def copy_and_rename_photos(source: Path, destination: Path) -> int:
    if not source.is_dir():
        raise ValueError(f"Source folder does not exist: {source}")

    photos = sorted(
        (
            path
            for path in source.iterdir()
            if path.is_file() and path.suffix.lower() in PHOTO_EXTENSIONS
        ),
        key=lambda path: path.name.casefold(),
    )

    targets = [
        destination / f"img_{number}{photo.suffix}"
        for number, photo in enumerate(photos, start=1)
    ]
    existing_targets = [target for target in targets if target.exists()]
    if existing_targets:
        names = ", ".join(str(path) for path in existing_targets)
        raise FileExistsError(f"Refusing to overwrite existing files: {names}")

    if photos:
        destination.mkdir(parents=True, exist_ok=True)
        for photo, target in zip(photos, targets):
            shutil.copy2(photo, target)

    return len(photos)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Copy photos to a folder and rename them img_1, img_2, etc."
    )
    default_source = Path(__file__).resolve().parent / "inital"
    parser.add_argument(
        "source",
        type=Path,
        nargs="?",
        default=default_source,
        help=f"Folder containing the photos (default: {default_source})",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Folder for the renamed copies (default: SOURCE/results)",
    )
    args = parser.parse_args()
    destination = args.output or args.source / "results"

    try:
        count = copy_and_rename_photos(args.source, destination)
    except (ValueError, FileExistsError) as error:
        parser.error(str(error))

    if count:
        print(f"Copied {count} photo(s) to {destination}")
    else:
        print(f"No supported photo files found in {args.source}")


if __name__ == "__main__":
    main()