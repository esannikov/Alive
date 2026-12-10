"""Bundle only the files needed to use and rebuild the portable Robot Passport kit."""
import argparse
import os
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

FILES = (
    'README.md',
    'Robot_Passport_Guide_RU.pdf',
    'PROMPTS.md',
    'REVIEW.md',
    'brief.template.json',
    'passport.template.json',
    'requirements.txt',
    'build_passport.py',
    'verify_passport.py',
    'render_card.py',
    'card.html',
    'slice_turnaround.py',
    'package_kit.py',
    'references/station-v2-orbit.jpg',
    'references/lon017-studio-light.jpg',
    'examples/lon-serial.brief.json',
    'examples/lon-serial.book.json',
    'examples/lon-serial.prompts-manifest.json',
)


def package(destination):
    root = Path(__file__).resolve().parent
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as tmp:
        temp = Path(tmp.name)
    try:
        with ZipFile(temp, 'w') as archive:
            for name in FILES:
                entry = ZipInfo(name)
                entry.external_attr = 0o100644 << 16
                archive.writestr(entry, (root / name).read_bytes(), compress_type=ZIP_DEFLATED)
        os.replace(temp, destination)
    finally:
        temp.unlink(missing_ok=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path)
    package(parser.parse_args().destination)
