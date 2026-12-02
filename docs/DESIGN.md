# DESIGN.md — PMCS Agent 網頁設計規則｜Web design rules

> 修改 `docs/index.html` 前請先讀本檔，讓網頁維持同一套風格。
> Read this before editing `docs/index.html` so the site keeps one consistent style.
>
> 風格參考 VoiceBox 編輯風設計系統（designmd.ai，MIT 授權），並依本專案的研究報告內容調整。
> Adapted from the VoiceBox editorial design system (designmd.ai, MIT license) for a company-research report.

## 1. 方向｜Direction

- 像一份**雜誌式的公司研究報告**：黑白為主、標題巨大、版面方正、結構靠框線。
  A **magazine-style company research report**: black and white, oversized headlines, square edges, structure drawn with rules.
- **紅色只給「焦點公司」與少數重點**，是手術刀不是油漆刷。
  **Red belongs to the focal company** and a few emphasis points only.
- 所有公司名稱、代號、顏色歸屬都從 `config.json` 讀取，不寫死。
  Company names, codes and color assignment always come from `config.json`.

## 2. 顏色｜Colors

| 變數 Token | 色碼 | 用途 Use |
|---|---|---|
| `--ink` | `#0a0a0a` | 文字、標題、粗分隔線、主要按鈕 Text, headings, rules, primary controls |
| `--ink-muted` | `#525252` | 次要文字、說明 Secondary text |
| `--ink-faint` | `#a3a3a3` | 提示、停用、編號 Hints, disabled, numbering |
| `--paper` | `#fafafa` | 頁面背景 Page background |
| `--paper-tint` / `--paper-shade` | `#f5f5f5` / `#e5e5e5` | 滑過、長條底色 Hover, bar tracks |
| `--rule` / `--rule-strong` | `#e5e5e5` / `#d4d4d4` | 細線、卡片框、輸入框 Hairlines, card and input borders |
| `--signal` | `#ef4444` | **焦點公司**、目前分頁底線、威脅 Focal company, active tab, threat |
| `--gain` | `#16a34a` | 機會 Opportunity |
| `--caution` | `#ca8a04` | 異常值警示 ⚠（F4-4）Anomaly flags |

**公司配色 Company colors**：焦點公司 `#ef4444`；競爭對手依 `config.json` 順序用 `#0a0a0a`、`#737373`、`#a3a3a3`、`#404040`、`#d4d4d4`（`companyColor()`）。
Focal company red; competitors take the greys in `config.json` order.

**五個構面 Dimensions**：權重長條用灰階由深到淺（成長性 → 現金流，`DIM_TONES`）。
Weight-bar segments use greys from dark to light.

## 3. 字型｜Typography

| 角色 Role | 字型 Font | 用在 Used for |
|---|---|---|
| 標題 Display | Archivo Black（中文：Noto Sans TC 900） | 報頭、區塊標題 h2、主角公司名、大字母 Masthead, h2, lead name |
| 內文 Body | Work Sans（中文：Noto Sans TC） | 一般文字、按鈕、表格公司欄 Body, controls |
| 數字 Mono | Space Mono | 所有數字、日期、代號 Numbers, dates, codes |

- 標題一律加 `font-synthesis: none`，避免假粗體。 Always `font-synthesis: none` on display type.
- 小標（overline）：11px、粗體、字距 0.12em、英文大寫（`.overline`）。 Overline labels: 11px bold, 0.12em tracking, uppercase.
- 區塊標題 h2：24px；報頭：最大 56px；主角分數：56px Space Mono。

## 4. 版面與間距｜Layout and spacing

- 基本單位 8px，只用 4、8、12、16、24、32、48、64。 Base unit 8px.
- **區塊不包卡片**：每個 `.panel` 上方一條 2px 黑線＋標題。 Panels are a 2px top rule plus a heading, not boxed cards.
- 卡片（分析、職缺、總覽）用 2px `--rule` 框；重點卡片可加 4px 頂線。 Cards use a 2px light border.
- **全站直角、沒有陰影、沒有漸層裝飾**（唯一例外：「無法判斷」的灰色斜線，有意義）。 No radius, no shadows, no decorative gradients.
- 響應式斷點：1000px（商業模式畫布）、900px（雙欄、五力）、760px（報頭、主角區、時間軸）。

## 5. 元件｜Components

| 元件 Component | 規則 Rule |
|---|---|
| 導覽列 Tabs | 01–09 編號對應 PRD；目前分頁 3px 紅色底線；黏在頂端；手機橫向滑動 |
| 勾選按鈕 Chips | 2px 灰框，選中黑底白字；公司前加色塊 `.swatch` |
| 分段按鈕 Segmented | 2px 黑框相疊，選中黑底 |
| 次要按鈕 `.btn` | 2px 黑框、11–12px 粗體大寫，滑過黑底，按下 `scale(0.97)` |
| 輸入框／下拉 Inputs | 2px `--rule-strong` 框，滑過或聚焦變黑 |
| 證據標籤 Evidence tags | 財報事實＝黑底實心；文件事實＝黑框；AI 推論＝虛線框＋斜體（PRD 7.5） |
| 機會／威脅 | 綠色 ▲ 機會、紅色 ▼ 威脅 |
| 強度 Intensity | ■■■ 高、■■□ 中、■□□ 低 |
| 引言 Pull quote | 左側 4px 紅線（情境結論） |
| 聚焦外框 Focus | `0 0 0 2px #fafafa, 0 0 0 4px #0a0a0a` |

## 6. 圖表｜Charts（Chart.js 4.4.7）

- 共用設定在 `applyChartDefaults()`：Work Sans、淡格線、黑色提示框、直角長條。 Shared defaults live in `applyChartDefaults()`.
- 焦點公司線條 3px 紅色並畫在最上層；其他公司 1.5px 黑灰。 Focal line 3px red on top; peers 1.5px grey.
- 折線不做平滑（`tension: 0`）。 No curve smoothing.
- 散布圖用自製外掛 `pointLabelPlugin` 直接在點旁標公司名，不另裝套件。

## 7. 動態｜Motion

- 只做 120–200ms 的顏色、寬度、按下縮放；緩動 `cubic-bezier(0.23, 1, 0.32, 1)`。 Short, functional transitions only.
- 尊重 `prefers-reduced-motion`。 Respect reduced-motion.

## 8. 不要做｜Don'ts

- 不加圓角、陰影、毛玻璃、背景光暈或彩色漸層。 No radius, shadows, blur, glows or colorful gradients.
- 不把紅色用在焦點公司以外的裝飾。 No decorative red.
- 不用彩虹色區分公司。 No rainbow palettes for companies.
- 外部文字一律 `textContent`，不用 `innerHTML`（AGENTS.md 資安規則）。 Always `textContent`, never `innerHTML`.
- 沒有資料時顯示「資料不足」，不留白、不編造。 Show "insufficient data" rather than blanks or invented content.
