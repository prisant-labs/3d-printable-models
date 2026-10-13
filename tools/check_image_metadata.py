"""Fail when an image carries EXIF metadata, such as GPS location, camera model or capture time.

Phone photos often record where and when they were taken. Published photos must be stripped
first. The check prints which kinds of metadata it found, never their values.

Usage:
  python tools/check_image_metadata.py IMAGE [IMAGE ...]
      Check each image, and exit 1 if any carries metadata.
  python tools/check_image_metadata.py --strip IMAGE [IMAGE ...]
      Rewrite each image without its metadata.
Needs: pip install pillow
"""

import sys
from pathlib import Path

from PIL import Image, ImageOps

GPS_IFD = 0x8825
SUMMARY_TAGS = {
    0x010F: "camera make",
    0x0110: "camera model",
    0x0132: "date",
    0x8769: "capture details",
}


def describe(exif: Image.Exif) -> list[str]:
    kinds = ["GPS location"] if exif.get_ifd(GPS_IFD) else []
    kinds += [name for tag, name in SUMMARY_TAGS.items() if tag in exif]
    return kinds or ["other EXIF fields"]


def strip(path: Path) -> None:
    with Image.open(path) as image:
        # Apply the EXIF rotation first, because stripping metadata also drops the rotation flag.
        clean = ImageOps.exif_transpose(image)
        # exif_transpose copies the remaining EXIF into info, and some formats would save it.
        clean.info = {}
        options = {"quality": 95} if image.format == "JPEG" else {}
        clean.save(path, format=image.format, **options)


def main(args: list[str]) -> int:
    do_strip = "--strip" in args
    found = 0
    for name in (a for a in args if a != "--strip"):
        path = Path(name)
        with Image.open(path) as image:
            exif = image.getexif()
        if not exif:
            continue
        if do_strip:
            strip(path)
            print(f"{path}: metadata removed")
        else:
            found += 1
            print(f"{path}: has {', '.join(describe(exif))}. Run with --strip to remove it.")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
