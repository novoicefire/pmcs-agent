"""
M3：依 data/raw 的三表計算 P0 財務指標，輸出 data/metrics.json。

P0 指標（PRD 7.4）：
- 成長性：營收年增率（季、TTM）
- 獲利性：毛利率、營業利益率
- 財務穩健：負債比率
- 經營效率：存貨週轉天數
- 現金流：營業現金流（單季／TTM）與營業現金流／營收

另產出各構面 0–100 分（以最新 TTM 在同組公司間相對排序）。
若尚無 segments.csv 有效資料，AI 營收比重標為資料不足。
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent


def load_config() -> dict:
    with (ROOT / "config.json").open(encoding="utf-8") as f:
        return json.load(f)


def load_statement(stock_id: str, key: str) -> pd.DataFrame:
    path = ROOT / "data" / "raw" / stock_id / f"{key}.json"
    if not path.exists():
        raise SystemExit(f"找不到 {path}，請先執行 scripts/01_fetch_financials.py")
    with path.open(encoding="utf-8") as f:
        payload = json.load(f)
    df = pd.DataFrame(payload.get("rows") or [])
    if df.empty:
        raise SystemExit(f"{path} 沒有資料列")
    return df


def series_by_type(df: pd.DataFrame, type_name: str) -> pd.Series:
    """回傳 date -> value 的序列。"""
    sub = df[df["type"] == type_name][["date", "value"]].copy()
    if sub.empty:
        return pd.Series(dtype=float)
    sub["date"] = sub["date"].astype(str)
    sub = sub.drop_duplicates("date", keep="last").set_index("date")["value"].astype(float)
    return sub.sort_index()


def first_existing(df: pd.DataFrame, candidates: list[str]) -> tuple[str | None, pd.Series]:
    for name in candidates:
        s = series_by_type(df, name)
        if not s.empty:
            return name, s
    return None, pd.Series(dtype=float)


def yoy(series: pd.Series) -> pd.Series:
    """與四季前比較的年增率。"""
    shifted = series.shift(4)
    out = (series - shifted) / shifted.replace(0, pd.NA)
    return out


def rolling_sum(series: pd.Series, window: int = 4) -> pd.Series:
    return series.rolling(window, min_periods=window).sum()


def safe_div(num: pd.Series, den: pd.Series) -> pd.Series:
    den2 = den.replace(0, pd.NA)
    return num / den2


def align_dates(*series_list: pd.Series) -> pd.DatetimeIndex:
    idx = None
    for s in series_list:
        if s.empty:
            continue
        cur = pd.to_datetime(s.index)
        idx = cur if idx is None else idx.union(cur)
    return pd.DatetimeIndex([]) if idx is None else idx.sort_values()


def to_pct(x: float | None, digits: int = 2) -> float | None:
    if x is None or pd.isna(x):
        return None
    return round(float(x) * 100, digits)


def to_num(x: float | None, digits: int = 2) -> float | None:
    if x is None or pd.isna(x):
        return None
    return round(float(x), digits)


def inventory_days_quarter(inventory: pd.Series, cogs: pd.Series) -> pd.Series:
    """單季存貨天數 ≈ 季末存貨 / 單季銷貨成本 × 90。"""
    return safe_div(inventory, cogs.abs()) * 90


def inventory_days_ttm(inventory: pd.Series, cogs: pd.Series) -> pd.Series:
    """TTM 存貨天數 ≈ 季末存貨 / 近四季銷貨成本 × 365。"""
    cogs_ttm = rolling_sum(cogs.abs(), 4)
    return safe_div(inventory, cogs_ttm) * 365


def company_metrics(stock_id: str, name_zh: str, name_en: str) -> dict:
    income = load_statement(stock_id, "income_statement")
    balance = load_statement(stock_id, "balance_sheet")
    cash = load_statement(stock_id, "cash_flow")

    revenue = series_by_type(income, "Revenue")
    gross = series_by_type(income, "GrossProfit")
    op_income = series_by_type(income, "OperatingIncome")
    cogs = series_by_type(income, "CostOfGoodsSold")

    assets_key, assets = first_existing(balance, ["TotalAssets", "Assets"])
    liab_key, liabilities = first_existing(
        balance,
        ["TotalLiabilities", "Liabilities", "TotalLiabilitiesAndEquities"],
    )
    # TotalLiabilitiesAndEquities 是負債+權益，不能當負債；若誤選則作廢
    if liab_key == "TotalLiabilitiesAndEquities":
        liab_key, liabilities = first_existing(balance, ["TotalLiabilities", "Liabilities"])

    inv_key, inventory = first_existing(
        balance,
        [
            "Inventories",
            "Inventory",
            "InventoriesNet",
            "CurrentInventories",
        ],
    )
    ocf = series_by_type(cash, "CashFlowsFromOperatingActivities")

    # 對齊到共同日期索引（字串）
    all_dates = sorted(
        set(revenue.index)
        | set(gross.index)
        | set(op_income.index)
        | set(assets.index)
        | set(liabilities.index)
        | set(inventory.index)
        | set(ocf.index)
        | set(cogs.index)
    )

    def get(s: pd.Series, d: str) -> float | None:
        if d not in s.index or pd.isna(s.loc[d]):
            return None
        return float(s.loc[d])

    rev_yoy_q = yoy(revenue)
    rev_ttm = rolling_sum(revenue, 4)
    rev_yoy_ttm = yoy(rev_ttm)
    gross_margin_q = safe_div(gross, revenue)
    op_margin_q = safe_div(op_income, revenue)
    debt_ratio_q = safe_div(liabilities, assets)
    inv_days_q = inventory_days_quarter(inventory, cogs)
    inv_days_ttm_s = inventory_days_ttm(inventory, cogs)
    ocf_ttm = rolling_sum(ocf, 4)
    ocf_margin_q = safe_div(ocf, revenue)
    ocf_margin_ttm = safe_div(ocf_ttm, rev_ttm)

    # TTM 毛利／營業利益：近四季合計 / 近四季營收
    gross_ttm = rolling_sum(gross, 4)
    op_ttm = rolling_sum(op_income, 4)
    gross_margin_ttm = safe_div(gross_ttm, rev_ttm)
    op_margin_ttm = safe_div(op_ttm, rev_ttm)

    # 年度：把同曆年四季加總（需滿 4 季才算）
    def annual_from_quarter(s: pd.Series) -> dict[str, float]:
        if s.empty:
            return {}
        tmp = s.copy()
        tmp.index = pd.to_datetime(tmp.index)
        yearly = tmp.groupby(tmp.index.year).sum()
        counts = tmp.groupby(tmp.index.year).count()
        out = {}
        for y, v in yearly.items():
            if int(counts.loc[y]) >= 4:
                out[str(int(y))] = float(v)
        return out

    annual_revenue = annual_from_quarter(revenue)
    annual_gross = annual_from_quarter(gross)
    annual_op = annual_from_quarter(op_income)
    annual_ocf = annual_from_quarter(ocf)

    quarters = []
    for d in all_dates:
        quarters.append(
            {
                "date": d,
                "revenue": to_num(get(revenue, d), 0),
                "gross_profit": to_num(get(gross, d), 0),
                "operating_income": to_num(get(op_income, d), 0),
                "operating_cash_flow": to_num(get(ocf, d), 0),
                "total_assets": to_num(get(assets, d), 0),
                "total_liabilities": to_num(get(liabilities, d), 0),
                "inventory": to_num(get(inventory, d), 0),
                "revenue_yoy": to_pct(get(rev_yoy_q, d)),
                "gross_margin": to_pct(get(gross_margin_q, d)),
                "operating_margin": to_pct(get(op_margin_q, d)),
                "debt_ratio": to_pct(get(debt_ratio_q, d)),
                "inventory_days": to_num(get(inv_days_q, d)),
                "ocf_to_revenue": to_pct(get(ocf_margin_q, d)),
                "revenue_ttm": to_num(get(rev_ttm, d), 0),
                "revenue_yoy_ttm": to_pct(get(rev_yoy_ttm, d)),
                "gross_margin_ttm": to_pct(get(gross_margin_ttm, d)),
                "operating_margin_ttm": to_pct(get(op_margin_ttm, d)),
                "inventory_days_ttm": to_num(get(inv_days_ttm_s, d)),
                "operating_cash_flow_ttm": to_num(get(ocf_ttm, d), 0),
                "ocf_to_revenue_ttm": to_pct(get(ocf_margin_ttm, d)),
            }
        )

    annual = []
    for y in sorted(annual_revenue):
        rev = annual_revenue.get(y)
        g = annual_gross.get(y)
        o = annual_op.get(y)
        c = annual_ocf.get(y)
        prev = str(int(y) - 1)
        yoy_rev = None
        if rev and prev in annual_revenue and annual_revenue[prev]:
            yoy_rev = (rev - annual_revenue[prev]) / annual_revenue[prev]
        annual.append(
            {
                "year": y,
                "revenue": to_num(rev, 0),
                "gross_profit": to_num(g, 0),
                "operating_income": to_num(o, 0),
                "operating_cash_flow": to_num(c, 0),
                "revenue_yoy": to_pct(yoy_rev),
                "gross_margin": to_pct(None if not rev else (None if g is None else g / rev)),
                "operating_margin": to_pct(None if not rev else (None if o is None else o / rev)),
                "ocf_to_revenue": to_pct(None if not rev else (None if c is None else c / rev)),
            }
        )

    latest = next((q for q in reversed(quarters) if q.get("gross_margin_ttm") is not None), None)

    return {
        "stock_id": stock_id,
        "name_zh": name_zh,
        "name_en": name_en,
        "field_map": {
            "total_assets": assets_key,
            "total_liabilities": liab_key,
            "inventory": inv_key,
            "operating_cash_flow": "CashFlowsFromOperatingActivities",
        },
        "latest_ttm": {
            "as_of": None if latest is None else latest["date"],
            "revenue_yoy_ttm": None if latest is None else latest["revenue_yoy_ttm"],
            "gross_margin_ttm": None if latest is None else latest["gross_margin_ttm"],
            "operating_margin_ttm": None if latest is None else latest["operating_margin_ttm"],
            "debt_ratio": None if latest is None else latest["debt_ratio"],
            "inventory_days_ttm": None if latest is None else latest["inventory_days_ttm"],
            "operating_cash_flow_ttm": None if latest is None else latest["operating_cash_flow_ttm"],
            "ocf_to_revenue_ttm": None if latest is None else latest["ocf_to_revenue_ttm"],
        },
        "quarters": quarters,
        "annual": annual,
    }


def minmax_score(values: dict[str, float | None], higher_better: bool) -> dict[str, float | None]:
    usable = {k: v for k, v in values.items() if v is not None}
    if not usable:
        return {k: None for k in values}
    if len(usable) == 1:
        only = next(iter(usable))
        return {k: (50.0 if k == only else None) for k in values}
    lo, hi = min(usable.values()), max(usable.values())
    out: dict[str, float | None] = {}
    for k, v in values.items():
        if v is None:
            out[k] = None
        elif hi == lo:
            out[k] = 50.0
        else:
            raw = (v - lo) / (hi - lo)
            score = raw if higher_better else (1 - raw)
            out[k] = round(score * 100, 1)
    return out


def dimension_scores(companies: list[dict]) -> dict[str, dict]:
    ids = [c["stock_id"] for c in companies]

    def pick(field: str) -> dict[str, float | None]:
        return {c["stock_id"]: c["latest_ttm"].get(field) for c in companies}

    growth = minmax_score(pick("revenue_yoy_ttm"), higher_better=True)
    gross = minmax_score(pick("gross_margin_ttm"), higher_better=True)
    opm = minmax_score(pick("operating_margin_ttm"), higher_better=True)
    debt = minmax_score(pick("debt_ratio"), higher_better=False)  # 負債越低越好
    inv = minmax_score(pick("inventory_days_ttm"), higher_better=False)
    cash = minmax_score(pick("ocf_to_revenue_ttm"), higher_better=True)

    result = {}
    for sid in ids:
        g = gross.get(sid)
        o = opm.get(sid)
        if g is None and o is None:
            profit = None
        elif g is None:
            profit = o
        elif o is None:
            profit = g
        else:
            profit = round((g + o) / 2, 1)
        result[sid] = {
            "growth": growth.get(sid),
            "profitability": profit,
            "financial_strength": debt.get(sid),
            "efficiency": inv.get(sid),
            "cash_flow": cash.get(sid),
        }
    return result


def load_ai_share_trend() -> dict:
    path = ROOT / "data" / "manual" / "segments.csv"
    if not path.exists():
        return {
            "status": "insufficient_data",
            "note_zh": "尚無 data/manual/segments.csv，無法計算分析主題的營收比重。",
            "note_en": "segments.csv is missing; theme revenue share cannot be computed.",
            "series": [],
        }
    df = pd.read_csv(path, encoding="utf-8-sig")
    if df.empty:
        return {
            "status": "insufficient_data",
            "note_zh": "segments.csv 是空的。",
            "note_en": "segments.csv is empty.",
            "series": [],
        }
    # 僅加總標為 AI 相關的比重（若同一期多列，加總；超過 100 則保留原值供人工檢查）
    work = df.copy()
    if "ai_related" not in work.columns or "revenue_share_pct" not in work.columns:
        return {
            "status": "insufficient_data",
            "note_zh": "segments.csv 缺少必要欄位。",
            "note_en": "segments.csv is missing required columns.",
            "series": [],
        }
    flag = work["ai_related"].astype(str).str.lower().isin(["1", "true", "yes", "y", "ai", "ai_related"])
    ai = work[flag]
    if ai.empty:
        return {
            "status": "insufficient_data",
            "note_zh": "segments.csv 沒有標示為分析主題相關的列。",
            "note_en": "No rows in segments.csv are tagged as in the analysis theme.",
            "series": [],
        }
    grouped = (
        ai.groupby(["company_code", "period"], dropna=False)["revenue_share_pct"]
        .sum()
        .reset_index()
        .sort_values(["company_code", "period"])
    )
    series = [
        {
            "company_code": str(r.company_code),
            "period": str(r.period),
            "ai_revenue_share_pct": to_num(r.revenue_share_pct),
        }
        for r in grouped.itertuples(index=False)
    ]
    return {"status": "ok", "series": series}


def main() -> int:
    config = load_config()
    companies_cfg = [config["focal"], *config.get("competitors", [])]
    print("=== M3 計算 P0 指標 ===")

    companies = []
    for c in companies_cfg:
        print(f"計算 {c.get('name_zh')}（{c['code']}）…")
        companies.append(
            company_metrics(str(c["code"]), c.get("name_zh", ""), c.get("name_en", ""))
        )

    scores = dimension_scores(companies)
    for c in companies:
        c["dimension_scores"] = scores[c["stock_id"]]

    # 抽查：印出最新 TTM 毛利率，方便手算核對
    print("\n最新 TTM 毛利率（請抽 1 家手算核對）：")
    for c in companies:
        lt = c["latest_ttm"]
        print(
            f"- {c['name_zh']} as_of={lt['as_of']}  "
            f"gross_margin_ttm={lt['gross_margin_ttm']}%  "
            f"op_margin_ttm={lt['operating_margin_ttm']}%  "
            f"rev_yoy_ttm={lt['revenue_yoy_ttm']}%"
        )
        # 顯示組成：近四季毛利與營收
        q = [x for x in c["quarters"] if x["date"] == lt["as_of"]]
        if q:
            # 找近四季
            dates = [x["date"] for x in c["quarters"]]
            if lt["as_of"] in dates:
                i = dates.index(lt["as_of"])
                last4 = c["quarters"][max(0, i - 3) : i + 1]
                gsum = sum(x["gross_profit"] or 0 for x in last4)
                rsum = sum(x["revenue"] or 0 for x in last4)
                if rsum:
                    hand = gsum / rsum * 100
                    print(
                        f"  手算提示：近四季毛利合計={gsum:,.0f}，營收合計={rsum:,.0f}，"
                        f"毛利率≈{hand:.2f}%"
                    )

    payload = {
        "meta": {
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "unit": "新台幣元；比率類為百分比；存貨天數為天",
            "p0_metrics": [
                "revenue_yoy",
                "revenue_yoy_ttm",
                "gross_margin",
                "operating_margin",
                "debt_ratio",
                "inventory_days",
                "operating_cash_flow",
                "ocf_to_revenue",
            ],
            "dimension_score_note_zh": "構面分數以各公司最新 TTM（負債比率、存貨天數用當季／TTM）在同組內 min-max 換算 0–100；獲利性取毛利率與營業利益率分數平均。",
            "dimension_score_note_en": "Dimension scores are min-max scaled 0–100 across peers on latest TTM values; profitability averages gross and operating margin scores.",
            "source_files": "data/raw/{code}/income_statement.json, balance_sheet.json, cash_flow.json",
        },
        "companies": companies,
        "ai_revenue_share": load_ai_share_trend(),
    }

    out = ROOT / "data" / "metrics.json"
    with out.open("w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    print(f"\n已寫入：{out}")
    print("=== M3 完成 ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
