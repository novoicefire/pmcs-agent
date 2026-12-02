"""
M0 環境檢查：確認 Python、套件、config.json、.env 都就緒。
不會印出 token 內容。
"""

from pathlib import Path
import json
import sys

from dotenv import load_dotenv
import os
import pandas as pd
import requests

# 專案根目錄（scripts 的上一層）
ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    print("=== PMCS Agent M0 環境檢查 ===")
    print(f"Python: {sys.version.split()[0]}")
    print(f"專案路徑: {ROOT}")
    print(f"requests: {requests.__version__}")
    print(f"pandas: {pd.__version__}")

    # 讀取公司設定（不含機密）
    config_path = ROOT / "config.json"
    if not config_path.exists():
        print("失敗：找不到 config.json")
        return 1
    with config_path.open(encoding="utf-8") as f:
        config = json.load(f)
    project = config.get("project", {})
    focal = config.get("focal", {})
    print(f"組別: {project.get('team_zh')} / {project.get('team_en')}")
    print(f"焦點公司: {focal.get('name_zh')}（{focal.get('code')}）")
    print(f"競爭對手數: {len(config.get('competitors', []))}")

    # 讀取 .env；只檢查「有沒有 token」，不印出內容
    env_path = ROOT / ".env"
    if not env_path.exists():
        print("失敗：找不到 .env")
        return 1
    load_dotenv(env_path)
    token = os.getenv("FINMIND_TOKEN", "").strip()
    if not token:
        print("失敗：FINMIND_TOKEN 是空的")
        return 1
    print("FinMind token: 已設定（內容不顯示）")

    print("=== 檢查通過：M0 測試程式成功 ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
