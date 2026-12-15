"""Build the EDA extension with Python 3, using the official SDK ZIP layout."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo

root = Path(__file__).resolve().parent
with ZipFile(root / "stm32-eda-migrate.eext", "w") as archive:
    for source, target in [("extension.json", "extension.json"), ("index.js", "dist/index.js")]:
        archive.writestr(ZipInfo(target), (root / source).read_text(encoding="utf-8").encode("utf-8"), compress_type=ZIP_DEFLATED)
