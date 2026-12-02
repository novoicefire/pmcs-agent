"""
M1／M2／M3 前置：依 config.json 抓焦點公司與競爭對手的
損益表、資產負債表、現金流量表（FinMind）。

- 快取到 data/raw/{代號}/
- 再次執行只補抓比快取更新的季度
- 現金流量表會把「年初累計」換算成單季後再存檔
- 請求失敗就停止，不無限重試；不印出 .env 內容
"""

from __future__ import annotations

import json
import os
import time
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
API_URL = "https://api.finmindtrade.com/api/v4/data"
REQUEST_PAUSE_SEC = 1.5

# 資料集設定：檔名、是否要把累計換成單季
DATASETS = {
    "income_statement": {
        "dataset": "TaiwanStockFinancialStatements",
        "label": "損益表",
        "ytd_to_quarter": False,
        "unit_note": "value 為新台幣元；FinMind 金額科目已是單季。",
    },
    "balance_sheet": {
        "dataset": "TaiwanStockBalanceSheet",
        "label": "資產負債表",
        "ytd_to_quarter": False,
        "unit_note": "value 為新台幣元；資產負債表為季末時點餘額。",
    },
    "cash_flow": {
        "dataset": "TaiwanStockCashFlowsStatement",
        "label": "現金流量表",
        "ytd_to_quarter": True,
        "unit_note": "value 為新台幣元；已將年初累計換算為單季。",
    },
}


def load_config() -> dict:
    with (ROOT / "config.json").open(encoding="utf-8") as f:
        return json.load(f)


def get_token() -> str:
    load_dotenv(ROOT / ".env")
    token = os.getenv("FINMIND_TOKEN", "").strip()
    if not token:
        raise SystemExit("找不到 FINMIND_TOKEN，請確認 .env 已填好。")
    return token


def quarter_end_dates(n: int, as_of: date | None = None) -> list[date]:
    today = as_of or date.today()
    y, m = today.year, today.month
    if m <= 3:
        q_end = date(y - 1, 12, 31)
    elif m <= 6:
        q_end = date(y, 3, 31)
    elif m <= 9:
        q_end = date(y, 6, 30)
    else:
        q_end = date(y, 9, 30)

    out: list[date] = []
    cur = q_end
    for _ in range(n):
        out.append(cur)
        if cur.month == 3:
            cur = date(cur.year - 1, 12, 31)
        elif cur.month == 6:
            cur = date(cur.year, 3, 31)
        elif cur.month == 9:
            cur = date(cur.year, 6, 30)
        else:
            cur = date(cur.year, 9, 30)
    return out


def cache_path(stock_id: str, key: str) -> Path:
    folder = ROOT / "data" / "raw" / stock_id
    folder.mkdir(parents=True, exist_ok=True)
    return folder / f"{key}.json"


def load_cache(path: Path) -> dict | None:
    if not path.exists():
        return None
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def save_cache(path: Path, payload: dict) -> None:
    with path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)


def fetch_dataset(stock_id: str, dataset: str, start_date: str, token: str, label: str) -> pd.DataFrame:
    headers = {"Authorization": f"Bearer {token}"}
    params = {"dataset": dataset, "data_id": stock_id, "start_date": start_date}
    print(f"  向 FinMind 請求 {stock_id} {label}（自 {start_date}）…")
    try:
        resp = requests.get(API_URL, headers=headers, params=params, timeout=90)
    except requests.RequestException as exc:
        raise SystemExit(f"網路錯誤，已停止：{exc}") from exc

    if resp.status_code in (401, 403):
        raise SystemExit(
            f"授權失敗（HTTP {resp.status_code}）。請檢查 token 或稍後再試，不要一直重試。"
        )
    if resp.status_code != 200:
        raise SystemExit(
            f"FinMind 回傳 HTTP {resp.status_code}，已停止。內容摘要：{resp.text[:200]}"
        )

    body = resp.json()
    rows = body.get("data") or []
    if not rows:
        raise SystemExit(f"{stock_id} {label} 回傳空資料，已停止。")
    return pd.DataFrame(rows)


def to_records(df: pd.DataFrame) -> list[dict]:
    cleaned = []
    for row in df.to_dict(orient="records"):
        item = {}
        for k, v in row.items():
            if pd.isna(v):
                item[k] = None
            elif hasattr(v, "item"):
                item[k] = v.item()
            else:
                item[k] = v
        cleaned.append(item)
    return cleaned


def filter_last_n_quarters(df: pd.DataFrame, n: int) -> pd.DataFrame:
    dates = sorted(df["date"].astype(str).unique())
    keep = set(dates[-n:]) if len(dates) >= n else set(dates)
    return df[df["date"].astype(str).isin(keep)].copy()


def convert_ytd_to_single_quarter(df: pd.DataFrame) -> pd.DataFrame:
    """把現金流量表的年初累計換成單季：Q1 不動，其後 = 本季累計 − 上季累計。"""
    if df.empty:
        return df
    work = df.copy()
    work["date"] = pd.to_datetime(work["date"])
    work["year"] = work["date"].dt.year
    work = work.sort_values(["type", "year", "date"])

    pieces = []
    for (_, _), g in work.groupby(["type", "year"], sort=False):
        g = g.copy()
        # 百分比科目（*_per）不換算
        if str(g["type"].iloc[0]).endswith("_per"):
            pieces.append(g)
            continue
        prev = None
        values = []
        for v in g["value"].tolist():
            if prev is None:
                values.append(v)
            else:
                values.append(None if pd.isna(v) or pd.isna(prev) else v - prev)
            prev = v
        g["value"] = values
        g["value_basis"] = "single_quarter_from_ytd"
        pieces.append(g)

    out = pd.concat(pieces, ignore_index=True)
    out["date"] = out["date"].dt.strftime("%Y-%m-%d")
    return out.drop(columns=["year"])


def fetch_one_statement(
    stock_id: str,
    name_zh: str,
    statement: str,
    key: str,
    n_quarters: int,
    token: str,
) -> dict:
    cfg = DATASETS[key]
    path = cache_path(stock_id, key)
    cached = load_cache(path)

    earliest = min(quarter_end_dates(n_quarters))
    # 現金流量換算單季時，需要多一季累計當起點，所以多抓一點
    start = (earliest - timedelta(days=500)).strftime("%Y-%m-%d")

    if cached and cached.get("rows"):
        # 現金流量若已是單季快取，補抓時仍用 API 原始累計較安全：整段重抓較單純
        # 這裡採：有快取且最新季已涵蓋目標最新季 → 略過；否則整段重抓
        old_dates = sorted({r["date"] for r in cached["rows"]})
        target_latest = max(quarter_end_dates(n_quarters)).strftime("%Y-%m-%d")
        if old_dates and old_dates[-1] >= target_latest and len(old_dates) >= n_quarters:
            print(f"  {cfg['label']}快取已是最新（至 {old_dates[-1]}），略過。")
            return cached["meta"]
        print(f"  {cfg['label']}快取需更新，重新抓取…")

    time.sleep(REQUEST_PAUSE_SEC)
    df = fetch_dataset(stock_id, cfg["dataset"], start, token, cfg["label"])

    needed = {"date", "stock_id", "type", "value"}
    missing = needed - set(df.columns)
    if missing:
        raise SystemExit(f"{stock_id} {cfg['label']} 缺少欄位 {missing}，已停止。")

    if cfg["ytd_to_quarter"]:
        df = convert_ytd_to_single_quarter(df)

    # 資產負債表略過 *_per，減少檔案雜訊（指標計算用絕對金額）
    if key == "balance_sheet":
        df = df[~df["type"].astype(str).str.endswith("_per")].copy()

    df = filter_last_n_quarters(df, n_quarters)
    df = df.sort_values(["date", "type"]).reset_index(drop=True)

    meta = {
        "stock_id": stock_id,
        "name_zh": name_zh,
        "statement": statement,
        "dataset": cfg["dataset"],
        "source": "FinMind",
        "source_url": API_URL,
        "unit_note": cfg["unit_note"],
        "ytd_converted": cfg["ytd_to_quarter"],
        "quarters_requested": n_quarters,
        "quarters_available": int(df["date"].nunique()),
        "date_min": str(df["date"].min()),
        "date_max": str(df["date"].max()),
        "fetched_at": datetime.now().isoformat(timespec="seconds"),
    }
    save_cache(path, {"meta": meta, "rows": to_records(df)})
    print(
        f"  已寫入 {path.name}：{meta['quarters_available']} 季 "
        f"（{meta['date_min']} ~ {meta['date_max']}）"
    )
    return meta


def main() -> int:
    config = load_config()
    token = get_token()
    n_quarters = int(config.get("period", {}).get("quarters", 20))
    companies = [config["focal"], *config.get("competitors", [])]

    print(f"=== 抓三表：共 {len(companies)} 家，近 {n_quarters} 季 ===")
    for company in companies:
        stock_id = str(company["code"])
        name_zh = company.get("name_zh", "")
        statement = company.get("statement", "")
        print(f"\n--- {name_zh}（{stock_id}）---")
        for key in DATASETS:
            fetch_one_statement(stock_id, name_zh, statement, key, n_quarters, token)

    print("\n=== 全部完成 ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
