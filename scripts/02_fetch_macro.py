"""
M3／F3：抓總體經濟數列到 data/macro/

1. 行政院主計總處（data.gov.tw 國民所得統計-常用資料-季）
   - 經濟成長率（%）季資料
   - 平均匯率（元／美元）季資料
2. 可選：FinMind TaiwanExchangeRate（USD）日資料，再算季平均做對照

不會印出 .env 內容；請求失敗就停止。
"""

from __future__ import annotations

import csv
import json
import os
import time
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
MACRO = ROOT / "data" / "macro"
DOCS_MACRO = ROOT / "docs" / "data"
DGBAS_XML_URL = "https://ws.dgbas.gov.tw/001/Upload/461/relfile/11525/230514/na8101a1q.xml"
FINMIND_URL = "https://api.finmindtrade.com/api/v4/data"
QUARTERS_KEEP = 20


def get_token() -> str:
    load_dotenv(ROOT / ".env")
    token = os.getenv("FINMIND_TOKEN", "").strip()
    if not token:
        raise SystemExit("找不到 FINMIND_TOKEN，請確認 .env 已填好。")
    return token


def period_to_label(period: str) -> str:
    # 2021Q1 -> 2021-Q1
    if len(period) == 6 and period[4] == "Q":
        return f"{period[:4]}-Q{period[5]}"
    return period


def parse_dgbas_xml(xml_path: Path) -> tuple[list[dict], list[dict]]:
    root = ET.fromstring(xml_path.read_text(encoding="utf-8"))
    gdp_rows: list[dict] = []
    fx_rows: list[dict] = []
    for obs in root.findall("Obs"):
        item = obs.findtext("Item") or ""
        typ = obs.findtext("TYPE") or ""
        if typ != "原始值":
            continue
        period = obs.findtext("TIME_PERIOD") or ""
        raw = (obs.findtext("Item_VALUE") or "").strip()
        if not period or not raw:
            continue
        try:
            value = float(raw)
        except ValueError:
            continue
        row = {
            "period": period_to_label(period),
            "value": value,
            "source": "行政院主計總處",
            "source_url": "https://data.gov.tw/dataset/6799",
        }
        if item == "經濟成長率(%)":
            gdp_rows.append(row)
        elif item == "平均匯率(元/美元)":
            fx_rows.append(row)
    gdp_rows.sort(key=lambda r: r["period"])
    fx_rows.sort(key=lambda r: r["period"])
    return gdp_rows, fx_rows


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fieldnames})


def fetch_finmind_usd_quarterly(token: str, start: str = "2020-01-01") -> list[dict]:
    headers = {"Authorization": f"Bearer {token}"}
    params = {
        "dataset": "TaiwanExchangeRate",
        "data_id": "USD",
        "start_date": start,
    }
    res = requests.get(FINMIND_URL, headers=headers, params=params, timeout=60)
    if res.status_code != 200:
        raise SystemExit(f"FinMind 匯率請求失敗：HTTP {res.status_code}")
    payload = res.json()
    if payload.get("msg") not in (None, "", "success") and not payload.get("data"):
        raise SystemExit(f"FinMind 回傳異常：{payload.get('msg')}")
    df = pd.DataFrame(payload.get("data") or [])
    if df.empty:
        return []
    df["date"] = pd.to_datetime(df["date"])
    # 即期買／賣平均；無效值略過
    for col in ("spot_buy", "spot_sell"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df[(df["spot_buy"] > 0) & (df["spot_sell"] > 0)].copy()
    df["mid"] = (df["spot_buy"] + df["spot_sell"]) / 2.0
    df["period"] = df["date"].dt.to_period("Q").astype(str).str.replace("Q", "-Q")
    q = df.groupby("period", as_index=False)["mid"].mean()
    rows = []
    for _, r in q.iterrows():
        rows.append(
            {
                "period": str(r["period"]),
                "value": round(float(r["mid"]), 4),
                "source": "FinMind TaiwanExchangeRate（季平均）",
                "source_url": "https://finmind.github.io/en/tutor/ExchangeRate/",
            }
        )
    return rows


def main() -> None:
    MACRO.mkdir(parents=True, exist_ok=True)
    DOCS_MACRO.mkdir(parents=True, exist_ok=True)

    print("下載主計總處國民所得常用資料（季）…")
    xml_path = MACRO / "_cache_na8101a1q.xml"
    res = requests.get(DGBAS_XML_URL, timeout=90)
    if res.status_code != 200:
        raise SystemExit(f"主計總處 XML 下載失敗：HTTP {res.status_code}")
    xml_path.write_bytes(res.content)
    gdp_all, fx_official = parse_dgbas_xml(xml_path)
    gdp = gdp_all[-QUARTERS_KEEP:]
    fx_q = fx_official[-QUARTERS_KEEP:]

    print(f"經濟成長率：取近 {len(gdp)} 季；官方平均匯率：近 {len(fx_q)} 季")
    write_csv(
        MACRO / "gdp_growth_quarterly.csv",
        gdp,
        ["period", "value", "source", "source_url"],
    )
    write_csv(
        MACRO / "usd_twd_quarterly.csv",
        fx_q,
        ["period", "value", "source", "source_url"],
    )

    print("向 FinMind 抓 USD 日匯率並換算季平均（對照用）…")
    time.sleep(1.0)
    token = get_token()
    fx_finmind = fetch_finmind_usd_quarterly(token)[-QUARTERS_KEEP:]
    write_csv(
        MACRO / "usd_twd_finmind_quarterly.csv",
        fx_finmind,
        ["period", "value", "source", "source_url"],
    )

    macro_json = {
        "generated_at": date.today().isoformat(),
        "note_zh": "經濟成長率與平均匯率來自行政院主計總處公開資料；FinMind 匯率為對照用季平均。",
        "note_en": "GDP growth and average FX are from DGBAS open data; FinMind FX is a quarterly-average cross-check.",
        "sources": [
            {
                "name_zh": "行政院主計總處／政府資料開放平臺 dataset 6799",
                "name_en": "DGBAS / data.gov.tw dataset 6799",
                "url": "https://data.gov.tw/dataset/6799",
            },
            {
                "name_zh": "FinMind TaiwanExchangeRate",
                "name_en": "FinMind TaiwanExchangeRate",
                "url": "https://finmind.github.io/en/tutor/ExchangeRate/",
            },
        ],
        "gdp_growth_yoy_pct": gdp,
        "usd_twd_avg": fx_q,
        "usd_twd_finmind_avg": fx_finmind,
    }
    (MACRO / "macro.json").write_text(
        json.dumps(macro_json, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (DOCS_MACRO / "macro.json").write_text(
        json.dumps(macro_json, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("已寫入 data/macro/*.csv、macro.json，並同步 docs/data/macro.json")


if __name__ == "__main__":
    main()
