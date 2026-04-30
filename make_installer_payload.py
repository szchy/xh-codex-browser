from __future__ import annotations

import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parent
DIST_DIR = ROOT / "dist" / "XH-CODEX-Browser"
PAYLOAD_DIR = ROOT / "build" / "installer_payload"
PAYLOAD_ZIP = PAYLOAD_DIR / "browser_payload.zip"


def main() -> int:
    if not DIST_DIR.exists():
        raise SystemExit(f"Browser build is missing: {DIST_DIR}")

    PAYLOAD_DIR.mkdir(parents=True, exist_ok=True)
    if PAYLOAD_ZIP.exists():
        PAYLOAD_ZIP.unlink()

    archive_base = str(PAYLOAD_ZIP.with_suffix(""))
    shutil.make_archive(archive_base, "zip", root_dir=DIST_DIR)
    print(PAYLOAD_ZIP)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
