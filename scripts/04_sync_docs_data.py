"""把分析產出同步到 docs/data/，供 GitHub Pages 靜態網頁讀取。"""

from __future__ import annotations

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_FILES = [
    ROOT / "data" / "metrics.json",
    ROOT / "data" / "analysis.json",
    ROOT / "data" / "manual" / "doc_sources.json",
    ROOT / "config.json",
]
DEST = ROOT / "docs" / "data"


def main() -> int:
    DEST.mkdir(parents=True, exist_ok=True)
    for src in SRC_FILES:
        if not src.exists():
            raise SystemExit(f"找不到 {src}")
        dest = DEST / src.name
        shutil.copy2(src, dest)
        print(f"已複製 {src.name} → {dest}")
    print("=== docs/data 同步完成 ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
