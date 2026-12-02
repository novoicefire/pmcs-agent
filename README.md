# PMCS Agent —（第 0 組｜Team 0）

**台灣上市櫃公司分析與 PM／PjM 職缺探索｜Taiwan-Listed Company Analysis & PM/PjM Job Explorer**

- 焦點公司 Focal company：聯發科 MediaTek（2454）
- 競爭對手 Competitors：聯詠 Novatek（3034）、瑞昱 Realtek（2379）、祥碩 ASMedia（5269）
- 分析主題 Theme：AI 相關產品｜AI-related products
- 網站 Website：（設定 GitHub Pages 後填入網址｜Add URL after enabling Pages）
- 主力 AI 工具 Lead AI tool：Cursor

> 本網站僅供學習用途，不構成投資或求職建議。| For learning purposes only; not investment or career advice.

---

## 1. 安裝（全程不需終端機）｜Installation (no terminal needed)

請只從**官方網站**下載。| Download only from **official websites**.

| 軟體 Software | Windows | Mac |
|---|---|---|
| Python 3.12 以上 | 從 python.org 下載安裝程式；安裝時勾選「Add python.exe to PATH」 | 從 python.org 下載 macOS 安裝程式，依畫面完成 |
| GitHub Desktop | 從 desktop.github.com 下載安裝 | 同左 |
| 主力 AI 工具 Lead AI tool | 依所選工具官方說明安裝桌面應用程式 | 同左 |

**資安設定（M0 必做）｜Security settings (required in M0)**

1. 先到 GitHub 網站的帳號設定 → Emails，勾選「Keep my email addresses private」，取得 noreply email；再到 GitHub Desktop 的 Git 設定（Windows：File → Options；Mac：GitHub Desktop → Settings）改用這個 email。
2. 確認 `.gitignore` 已在專案資料夾內，**再**做第一次 Commit。
3. 在 AI 工具中確認**沒有**開啟「全部自動核准」或「完全存取」模式。
4. 查看 AI 工具的資料使用設定（是否用於模型訓練），依學校規範設定。

## 2. 申請 FinMind token｜Get a FinMind token

1. 到 FinMind 官方網站註冊並驗證信箱，取得**你自己的** token。
2. 把專案中的 `.env.example` 複製一份並改名為 `.env`，在 `FINMIND_TOKEN=` 後面貼上 token。
3. **不要把 token 貼進任何 AI 對話、截圖或群組訊息。** 若不小心外洩，立即到 FinMind 重新產生 token。

## 3. 用 AI 代理開啟專案｜Open the project with your AI agent

1. 在你選的主力 AI 工具中，開啟本專案資料夾（`pmcs-agent`）。
2. 第一句話可以這樣說：

   > 我是程式初學者，不會用終端機。請先讀 AGENTS.md 與 PRD.md，再從 M0 開始。需要執行的指令請你執行，執行前先用白話告訴我要做什麼。

3. 之後依 PRD 第 10 節的里程碑，一次做一個。

## 4. 換成你的公司｜Switch to your company

1. 把 `config.example.json` 複製一份，改名為 `config.json`。
2. 修改組別代號、分析主題、焦點公司與 1–3 家競爭對手（代號、中英文名稱、上市 TWSE／上櫃 TPEx）。
3. 請 AI 代理依 PRD 7.1.1 建議每家公司用合併或個體報表，確認後寫入 `config.json`。
4. 若分析主題不是 AI 相關產品，依 PRD 7.2.1 的格式寫出你們自己的產品判斷原則，並更新 `AGENTS.md` 第 4 節第 5 點。
5. 下載年報與法說會 PDF 到 `data/docs/{公司代號}/`；手動蒐集職缺到 `data/jobs/jobs.csv`。
6. 依序請 AI 代理執行：抓財報 → 算指標 → 文件摘錄 → 分析與職缺整理 → 網頁 → 部署前資安檢查 → 部署。

## 5. 每天協作｜Daily teamwork

- 開工前：GitHub Desktop 按「Pull」。
- 收工前：「Commit」並「Push」。
- 只改自己角色的資料夾（見 `AGENTS.md` 第 6 節）；改 `config.json`、`AGENTS.md` 前先告知全組。

## 6. 資料來源｜Data sources

| 資料 Data | 來源 Source |
|---|---|
| 財務資料 Financials | FinMind；TWSE／TPEx OpenAPI |
| 文件 Documents | 公開資訊觀測站（MOPS）年報與法說會資料；公司官網 |
| 總體資料 Macro | 本組尚未匯入（分析中標示資料不足） |
| 職缺 Jobs | 公司徵才頁、104 人力銀行、LinkedIn（手動蒐集公開資訊，以原始網站為準） |

部署前請確認各資料來源的使用條款。| Check each source's terms of use before deploying.

## 7. 本機預覽網站｜Preview the site locally

1. 請 AI 代理在 `docs` 資料夾啟動本機伺服器（勿直接雙擊 HTML）。
2. 用瀏覽器開啟顯示的網址（常見為 `http://127.0.0.1:8765/`）。
3. 檢查總覽、財務、職缺探索、決策面板、資料說明，以及中／EN 切換。

## 8. 部署到 GitHub Pages｜Deploy with GitHub Pages

1. 用 **GitHub Desktop** 把 `pmcs-agent` 資料夾建成 GitHub 上的**公開** repo（第一次 Commit 前確認 `.gitignore` 已存在）。
2. Commit 時**不要**納入：`.env`、任何 `.pdf`、`PRD.md`／`PRD_EN.md`／`PRD_*.md`、`.venv`。
3. Push 到 GitHub 後，開啟 repo → **Settings** → **Pages**。
4. Source 選 **Deploy from a branch**；Branch 選 `main`（或 `master`），資料夾選 **`/docs`** → Save。
5. 等待 1–3 分鐘，用顯示的網址在電腦與手機開啟檢查。
6. 把網址填回本 README 的「網站 Website」欄。

## 9. 常見問題｜Troubleshooting

| 狀況 Problem | 處理 What to do |
|---|---|
| 抓資料出現 401／403 | token 錯誤或額度用完；確認 `.env`，稍後再試，不要一直重試 |
| Excel 開 CSV 是亂碼 | 請 AI 代理把 CSV 存成 UTF-8 with BOM |
| 第 4 季營收特別高 | 可能是全年累計數字，請 AI 代理換算成單季（PRD F1-8） |
| 公司是銀行或保險業 | 財報格式不同，不適用本範本，請換一家公司 |
| GitHub Desktop 出現衝突 | 先不要按任何合併按鈕，請負責該資料夾的組員處理，或請 AI 代理用白話說明 |
| Pages 開不起來 | 確認 repo 為 Public、Pages 資料夾是 `/docs`，且 `docs/index.html` 已推上 |
