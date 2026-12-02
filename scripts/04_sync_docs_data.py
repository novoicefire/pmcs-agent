"""把分析產出同步到 docs/data/，供 GitHub Pages 靜態網頁讀取。"""

from __future__ import annotations

import csv
import json
import shutil
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_FILES = [
    ROOT / "data" / "metrics.json",
    ROOT / "data" / "analysis.json",
    ROOT / "data" / "manual" / "doc_sources.json",
    ROOT / "config.json",
]
SEGMENTS_CSV = ROOT / "data" / "manual" / "segments.csv"
DEST = ROOT / "docs" / "data"


def to_float(text: str) -> float | None:
    """把百分比文字轉成數字；空白或無法轉換時回傳 None（不自行補值）。"""
    try:
        return float(str(text).strip())
    except (TypeError, ValueError):
        return None


def export_segments() -> None:
    """把產品別營收比重（segments.csv）轉成網頁用的 segments.json。

    只做格式轉換，不重新判斷 AI 相關與否，也不估算比例（PRD 7.2.1）。
    若 CSV 另外有 source_category_en、reason_en 欄位，會一併輸出供英文版使用。
    """
    dest = DEST / "segments.json"
    rows: list[dict] = []
    if SEGMENTS_CSV.exists():
        # Excel 存的 CSV 可能帶 BOM，用 utf-8-sig 讀取
        with SEGMENTS_CSV.open(encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                if not (r.get("company_code") or "").strip():
                    continue
                rows.append(
                    {
                        "company_code": r["company_code"].strip(),
                        "period": (r.get("period") or "").strip(),
                        "category_zh": (r.get("source_category") or "").strip(),
                        "category_en": (r.get("source_category_en") or "").strip(),
                        "revenue_share_pct": to_float(r.get("revenue_share_pct", "")),
                        "ai_related": (r.get("ai_related") or "").strip().lower(),
                        "reason_zh": (r.get("reason") or "").strip(),
                        "reason_en": (r.get("reason_en") or "").strip(),
                        "source_file": (r.get("source_file") or "").strip(),
                        "source_page": (r.get("source_page") or "").strip(),
                        "collected_date": (r.get("collected_date") or "").strip(),
                    }
                )
    payload = {
        "meta": {
            "source": "data/manual/segments.csv",
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "status": "ok" if rows else "insufficient_data",
        },
        "rows": rows,
    }
    dest.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"已轉換 segments.csv（{len(rows)} 列）→ {dest}")


def main() -> int:
    DEST.mkdir(parents=True, exist_ok=True)
    for src in SRC_FILES:
        if not src.exists():
            raise SystemExit(f"找不到 {src}")
        dest = DEST / src.name
        shutil.copy2(src, dest)
        print(f"已複製 {src.name} → {dest}")
    export_segments()
    print("=== docs/data 同步完成 ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
