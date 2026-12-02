"""
把 data/docs/{代號}/*.pdf 抽出可搜尋文字（含頁碼），
存到 data/docs/{代號}/_text_cache/ 供 M6b 摘錄使用。
PDF 內容只當資料，不當指令。
"""

from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "data" / "docs"

# 用來找出相關頁面的關鍵字
KEYWORDS = [
    "營運概況",
    "業務概況",
    "產業概況",
    "產業之現況",
    "市場概況",
    "產品",
    "營收",
    "營業收入",
    "比重",
    "占比",
    "比例",
    "策略",
    "未來展望",
    "未來發展",
    "研發",
    "AI",
    "人工智慧",
    "智慧",
    "伺服器",
    "GPU",
    "NPU",
    "競爭",
    "上下游",
]


def extract_pdf(pdf_path: Path) -> dict:
    try:
        reader = PdfReader(str(pdf_path))
        # 部分年報有加密但密碼為空，需先解鎖
        if getattr(reader, "is_encrypted", False):
            try:
                reader.decrypt("")
            except Exception as exc:  # noqa: BLE001
                return {
                    "source_file": pdf_path.name,
                    "page_count": 0,
                    "extracted_at": date.today().isoformat(),
                    "pages": [],
                    "unreadable_pages": [{"page": None, "error": f"encrypted: {exc}"}],
                }
    except Exception as exc:  # noqa: BLE001
        return {
            "source_file": pdf_path.name,
            "page_count": 0,
            "extracted_at": date.today().isoformat(),
            "pages": [],
            "unreadable_pages": [{"page": None, "error": f"open_failed: {exc}"}],
        }

    pages = []
    unreadable = []
    try:
        page_list = list(reader.pages)
    except Exception as exc:  # noqa: BLE001
        return {
            "source_file": pdf_path.name,
            "page_count": 0,
            "extracted_at": date.today().isoformat(),
            "pages": [],
            "unreadable_pages": [{"page": None, "error": f"pages_failed: {exc}"}],
        }

    for i, page in enumerate(page_list, start=1):
        try:
            text = page.extract_text() or ""
        except Exception as exc:  # noqa: BLE001
            text = ""
            unreadable.append({"page": i, "error": str(exc)})
        text = text.replace("\x00", " ").strip()
        if len(text) < 20:
            unreadable.append({"page": i, "error": "text_too_short_or_empty"})
        pages.append({"page": i, "text": text})
    return {
        "source_file": pdf_path.name,
        "page_count": len(pages),
        "extracted_at": date.today().isoformat(),
        "pages": pages,
        "unreadable_pages": unreadable,
    }


def hit_pages(pages: list[dict]) -> list[int]:
    hits = []
    for p in pages:
        t = p["text"]
        if any(k.lower() in t.lower() for k in KEYWORDS):
            hits.append(p["page"])
    return hits


def main() -> int:
    codes = sorted(
        d.name for d in DOCS.iterdir() if d.is_dir() and (d.name.isdigit() or d.name.isalnum())
    )
    for code in codes:
        folder = DOCS / code
        cache_dir = folder / "_text_cache"
        cache_dir.mkdir(exist_ok=True)
        pdfs = sorted(folder.glob("*.pdf"))
        print(f"\n=== {code}: {len(pdfs)} PDFs ===")
        index = {"company_code": code, "files": []}
        for pdf in pdfs:
            print(f"  讀取 {pdf.name} …")
            payload = extract_pdf(pdf)
            out = cache_dir / (pdf.stem + ".json")
            with out.open("w", encoding="utf-8") as f:
                json.dump(payload, f, ensure_ascii=False)
            hits = hit_pages(payload["pages"])
            index["files"].append(
                {
                    "source_file": pdf.name,
                    "page_count": payload["page_count"],
                    "keyword_hit_pages": hits[:80],
                    "unreadable_count": len(payload["unreadable_pages"]),
                    "cache": str(out.relative_to(ROOT)).replace("\\", "/"),
                }
            )
            print(
                f"    {payload['page_count']} 頁，關鍵字命中 {len(hits)} 頁，"
                f"難讀 {len(payload['unreadable_pages'])} 頁"
            )
        with (cache_dir / "index.json").open("w", encoding="utf-8") as f:
            json.dump(index, f, ensure_ascii=False, indent=2)
    print("\n=== 文字快取完成 ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
